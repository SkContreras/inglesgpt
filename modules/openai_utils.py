"""Utility helpers for working with OpenAI-like responses."""
from typing import Any


def get_response_content(response: Any) -> str:
    """Return the message content safely for different response shapes.

    Handles dict-like and object-like responses and always returns a string (or empty string).
    """
    try:
        if not response:
            return ""

        choices = getattr(response, 'choices', None) or (response.get('choices') if isinstance(response, dict) else None)
        if not choices:
            return ""

        first = choices[0]
        content = None

        if isinstance(first, dict):
            msg = first.get('message')
            if isinstance(msg, dict):
                content = msg.get('content') or msg.get('text')
            else:
                content = first.get('text') or first.get('content')
        else:
            msg = getattr(first, 'message', None)
            if msg is not None:
                content = getattr(msg, 'content', None) or getattr(msg, 'text', None)
            else:
                content = getattr(first, 'text', None) or getattr(first, 'content', None)

        if content is None:
            return ""
        return str(content).strip()
    except Exception:
        return ""
