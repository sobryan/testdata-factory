"""Template refinement using LLM."""

import json
import os
from typing import Any, Optional

from anthropic import Anthropic

from .context_builder import build_schema_analysis_context, build_refinement_context
from .prompts import SCHEMA_ANALYSIS_PROMPT, TEMPLATE_REFINEMENT_PROMPT


class LLMClient:
    """Client for interacting with Anthropic Claude API."""

    def __init__(self, api_key: Optional[str] = None, model: str = "claude-sonnet-4-20250514"):
        """
        Initialize LLM client.

        Args:
            api_key: Anthropic API key (defaults to ANTHROPIC_API_KEY env var)
            model: Model to use
        """
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        if not self.api_key:
            raise ValueError(
                "ANTHROPIC_API_KEY must be set in environment or passed to constructor"
            )

        self.model = model
        self.client = Anthropic(api_key=self.api_key)

    def complete(
        self, prompt: str, max_tokens: int = 4096, temperature: float = 0.0
    ) -> str:
        """
        Get completion from Claude.

        Args:
            prompt: Prompt text
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature

        Returns:
            Generated text
        """
        message = self.client.messages.create(
            model=self.model,
            max_tokens=max_tokens,
            temperature=temperature,
            messages=[{"role": "user", "content": prompt}],
        )

        return message.content[0].text


class SchemaAnalyzer:
    """Analyze schemas using LLM."""

    def __init__(self, llm_client: Optional[LLMClient] = None):
        """
        Initialize schema analyzer.

        Args:
            llm_client: LLM client instance
        """
        self.llm_client = llm_client or LLMClient()

    def analyze_schema(
        self,
        schema_ddl: str,
        examples: dict[str, list[dict[str, Any]]],
        user_rules: Optional[dict[str, Any]] = None,
    ) -> dict[str, Any]:
        """
        Analyze schema and examples to create template.

        Args:
            schema_ddl: SQL DDL statements
            examples: Example data organized by table
            user_rules: Optional user-provided rules

        Returns:
            Template analysis as dictionary
        """
        context = build_schema_analysis_context(
            schema_ddl, examples, user_rules or {}
        )
        prompt = SCHEMA_ANALYSIS_PROMPT.format(**context)

        response = self.llm_client.complete(prompt, max_tokens=8000)

        # Extract JSON from response
        try:
            # Try to find JSON in response
            start_idx = response.find("{")
            end_idx = response.rfind("}") + 1
            if start_idx >= 0 and end_idx > start_idx:
                json_str = response[start_idx:end_idx]
                return json.loads(json_str)
            else:
                # If no JSON found, return raw response
                return {"raw_response": response}
        except json.JSONDecodeError:
            return {"raw_response": response}


class TemplateRefiner:
    """Refine templates based on user feedback."""

    def __init__(self, llm_client: Optional[LLMClient] = None):
        """
        Initialize template refiner.

        Args:
            llm_client: LLM client instance
        """
        self.llm_client = llm_client or LLMClient()

    def refine_template(
        self,
        template: Any,
        issues: dict[str, Any],
        corrections: list[dict[str, Any]],
    ) -> dict[str, Any]:
        """
        Refine template based on user corrections.

        Args:
            template: Current template
            issues: Sample data with issues
            corrections: User corrections

        Returns:
            Refinement suggestions as dictionary
        """
        context = build_refinement_context(template, issues, corrections)
        prompt = TEMPLATE_REFINEMENT_PROMPT.format(**context)

        response = self.llm_client.complete(prompt, max_tokens=8000)

        # Extract JSON from response
        try:
            start_idx = response.find("{")
            end_idx = response.rfind("}") + 1
            if start_idx >= 0 and end_idx > start_idx:
                json_str = response[start_idx:end_idx]
                return json.loads(json_str)
            else:
                return {"raw_response": response}
        except json.JSONDecodeError:
            return {"raw_response": response}
