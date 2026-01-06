"""Mistral API client wrapper for tool calling."""

import os
from typing import Any

from mistralai import Mistral


class MistralClient:
    """Wrapper around Mistral API with tool calling support."""

    def __init__(self, model: str = "mistral-large-latest", api_key: str | None = None):
        """Initialize Mistral client.

        Args:
            model: Model identifier to use.
            api_key: Mistral API key. If not provided, reads from MISTRAL_API_KEY env var.

        Raises:
            ValueError: If no API key is provided or found in environment.
        """
        if api_key is None:
            api_key = os.getenv("MISTRAL_API_KEY")
            if api_key is None:
                raise ValueError(
                    "Mistral API key must be provided via api_key parameter or "
                    "MISTRAL_API_KEY environment variable"
                )

        self.client = Mistral(api_key=api_key)
        self.model = model

    def chat(
        self,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]] | None = None,
    ) -> Any:
        """Send a chat request to Mistral.

        Args:
            messages: Conversation messages in Mistral format.
            tools: Available tools in Mistral's tool definition format.

        Returns:
            Mistral API response.
        """
        # Type ignore for Mistral SDK type compatibility
        response = self.client.chat.complete(
            model=self.model,
            messages=messages,  # type: ignore
            tools=tools,  # type: ignore
        )

        return response
