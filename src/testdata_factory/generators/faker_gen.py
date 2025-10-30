"""Faker-based generators for realistic test data."""

import random
from typing import Any, Optional

from faker import Faker

from .base import BaseGenerator


class FakerGenerator(BaseGenerator):
    """Generator using Faker library for realistic data."""

    def __init__(self, config: dict[str, Any], seed: Optional[int] = None):
        """
        Initialize Faker generator.

        Args:
            config: Configuration with 'provider' and optional 'locale', 'args', 'kwargs'
            seed: Random seed for reproducibility
        """
        super().__init__(config, seed)
        self.locale = config.get("locale", "en_US")
        self.provider = config.get("provider")
        self.args = config.get("args", [])
        self.kwargs = config.get("kwargs", {})

        if not self.provider:
            raise ValueError("Faker generator requires 'provider' in config")

        self.faker = Faker(self.locale)
        if seed is not None:
            Faker.seed(seed)
            random.seed(seed)

    def generate(self) -> Any:
        """Generate value using Faker provider."""
        provider_method = getattr(self.faker, self.provider)
        return provider_method(*self.args, **self.kwargs)


# Convenience generators for common types
class EmailGenerator(FakerGenerator):
    """Generator for email addresses."""

    def __init__(self, config: dict[str, Any], seed: Optional[int] = None):
        config["provider"] = "email"
        super().__init__(config, seed)


class NameGenerator(FakerGenerator):
    """Generator for person names."""

    def __init__(self, config: dict[str, Any], seed: Optional[int] = None):
        config["provider"] = config.get("provider", "name")
        super().__init__(config, seed)


class PhoneGenerator(FakerGenerator):
    """Generator for phone numbers."""

    def __init__(self, config: dict[str, Any], seed: Optional[int] = None):
        config["provider"] = "phone_number"
        super().__init__(config, seed)


class AddressGenerator(FakerGenerator):
    """Generator for addresses."""

    def __init__(self, config: dict[str, Any], seed: Optional[int] = None):
        config["provider"] = config.get("provider", "address")
        super().__init__(config, seed)


class CompanyGenerator(FakerGenerator):
    """Generator for company names."""

    def __init__(self, config: dict[str, Any], seed: Optional[int] = None):
        config["provider"] = "company"
        super().__init__(config, seed)


class TextGenerator(FakerGenerator):
    """Generator for text content."""

    def __init__(self, config: dict[str, Any], seed: Optional[int] = None):
        max_chars = config.get("max_chars", 200)
        config["provider"] = "text"
        config["kwargs"] = {"max_nb_chars": max_chars}
        super().__init__(config, seed)


class DateGenerator(FakerGenerator):
    """Generator for dates."""

    def __init__(self, config: dict[str, Any], seed: Optional[int] = None):
        config["provider"] = config.get("provider", "date_this_year")
        super().__init__(config, seed)


class DateTimeGenerator(FakerGenerator):
    """Generator for date-time values."""

    def __init__(self, config: dict[str, Any], seed: Optional[int] = None):
        config["provider"] = config.get("provider", "date_time_this_year")
        super().__init__(config, seed)


class CurrencyGenerator(FakerGenerator):
    """Generator for currency amounts."""

    def __init__(self, config: dict[str, Any], seed: Optional[int] = None):
        min_value = config.get("min", 0)
        max_value = config.get("max", 10000)
        decimals = config.get("decimals", 2)

        config["provider"] = "pydecimal"
        config["kwargs"] = {
            "left_digits": len(str(max_value)),
            "right_digits": decimals,
            "positive": True,
            "min_value": min_value,
            "max_value": max_value,
        }
        super().__init__(config, seed)
