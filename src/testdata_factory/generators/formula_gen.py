"""Formula-based generators for computed values."""

from typing import Any, Callable, Optional

from .base import BaseGenerator


class FormulaGenerator(BaseGenerator):
    """Generator for computed values based on formulas."""

    def __init__(
        self,
        config: dict[str, Any],
        seed: Optional[int] = None,
        context: Optional[dict[str, Any]] = None,
    ):
        """
        Initialize formula generator.

        Args:
            config: Configuration with 'formula' (Python expression)
            seed: Random seed (not typically used)
            context: Context dictionary with values for formula evaluation
        """
        super().__init__(config, seed)
        self.formula = config.get("formula")
        if not self.formula:
            raise ValueError("Formula generator requires 'formula' in config")

        self.context = context or {}

    def set_context(self, context: dict[str, Any]) -> None:
        """
        Set context for formula evaluation.

        Args:
            context: Dictionary of variable name to value mappings
        """
        self.context = context

    def generate(self) -> Any:
        """
        Generate value by evaluating formula.

        Returns:
            Computed value
        """
        # Create a safe evaluation environment
        # Note: In production, consider using a safer evaluation method
        # or a dedicated expression library like simpleeval
        try:
            result = eval(self.formula, {"__builtins__": {}}, self.context)
            return result
        except Exception as e:
            raise ValueError(f"Error evaluating formula '{self.formula}': {e}")


class LookupGenerator(BaseGenerator):
    """Generator for values looked up from parent table references."""

    def __init__(
        self,
        config: dict[str, Any],
        seed: Optional[int] = None,
        lookup_fn: Optional[Callable[[str, str], Any]] = None,
    ):
        """
        Initialize lookup generator.

        Args:
            config: Configuration with 'parent_table', 'parent_column'
            seed: Random seed (not used)
            lookup_fn: Function to retrieve value from parent table
        """
        super().__init__(config, seed)
        self.parent_table = config.get("parent_table")
        self.parent_column = config.get("parent_column")

        if not self.parent_table or not self.parent_column:
            raise ValueError(
                "Lookup generator requires 'parent_table' and 'parent_column' in config"
            )

        self.lookup_fn = lookup_fn
        self.cache: list[Any] = []
        self.cache_index = 0

    def set_lookup_function(self, lookup_fn: Callable[[str, str], Any]) -> None:
        """
        Set lookup function.

        Args:
            lookup_fn: Function that takes (table_name, column_name) and returns a value
        """
        self.lookup_fn = lookup_fn

    def set_cache(self, values: list[Any]) -> None:
        """
        Set cached values for lookup.

        Args:
            values: List of possible values to choose from
        """
        self.cache = values
        self.cache_index = 0

    def generate(self) -> Any:
        """
        Generate value from lookup cache.

        Returns:
            Value from parent table
        """
        if not self.cache:
            if self.lookup_fn:
                return self.lookup_fn(self.parent_table, self.parent_column)
            raise ValueError("No lookup cache or lookup function available")

        # Cycle through cached values
        value = self.cache[self.cache_index % len(self.cache)]
        self.cache_index += 1
        return value

    def reset(self) -> None:
        """Reset cache index."""
        self.cache_index = 0


class StaticGenerator(BaseGenerator):
    """Generator for static/constant values."""

    def __init__(self, config: dict[str, Any], seed: Optional[int] = None):
        """
        Initialize static generator.

        Args:
            config: Configuration with 'value' key
            seed: Random seed (not used)
        """
        super().__init__(config, seed)
        self.value = config.get("value")

    def generate(self) -> Any:
        """Return static value."""
        return self.value
