"""Google AI (Gemini) integration for OKTIMAS.

Official Google AI SDK for Gemini models.

License: Apache-2.0 (compatible with OKTIMAS)
Original: https://github.com/google-gemini/ai
"""

from __future__ import annotations

import logging
from typing import Any

_logger = logging.getLogger("oktimas.google_ai")

# Check if google-genai is available
try:
    import google.generativeai as genai
    from google.generativeai import GenerativeModel, configure
    from google.generativeai.types import GenerationConfig, HarmCategory, HarmBlockThreshold
    _GOOGLE_AI_AVAILABLE = True
except Exception:
    _GOOGLE_AI_AVAILABLE = False
    genai = None
    GenerativeModel = None
    configure = None
    GenerationConfig = None
    HarmCategory = None
    HarmBlockThreshold = None


def is_google_ai_available() -> bool:
    """Check if google-generativeai is installed."""
    if not _GOOGLE_AI_AVAILABLE:
        _logger.warning("google-generativeai not installed. Run: pip install google-generativeai")
    return _GOOGLE_AI_AVAILABLE


def _check_available() -> bool:
    """Check if google-generativeai is installed."""
    return is_google_ai_available()


def google_ai_memory_add(text: str, namespace: str = "google_ai") -> str:
    """Add text to OKTIMAS memory layer under google_ai namespace."""
    try:
        from brain import memory_layer as ml
        return ml.mem_add(text, ns=namespace)
    except Exception as e:
        _logger.error(f"Failed to add memory: {e}")
        return f"Error: {e}"


def google_ai_memory_search(query: str, namespace: str = "google_ai", k: int = 3) -> list:
    """Search OKTIMAS memory layer for google_ai namespace."""
    try:
        from brain import memory_layer as ml
        return ml.mem_search(query, ns=namespace, k=k)
    except Exception as e:
        _logger.error(f"Failed to search memory: {e}")
        return []


def configure_api(api_key: str) -> None:
    """Configure the Google AI API key.
    
    Args:
        api_key: Google AI API key
    """
    if not _check_available():
        raise ImportError("google-generativeai not available")
    
    genai.configure(api_key=api_key)


def create_model(
    model_name: str = "gemini-1.5-pro",
    generation_config: dict[str, Any] | None = None,
    safety_settings: dict[Any, Any] | None = None,
) -> Any:
    """Create a GenerativeModel instance.
    
    Args:
        model_name: Model name (e.g., "gemini-1.5-pro", "gemini-1.5-flash")
        generation_config: Generation configuration
        safety_settings: Safety settings for content filtering
    
    Returns:
        GenerativeModel instance
    """
    if not _check_available():
        raise ImportError("google-generativeai not available")
    
    config = GenerationConfig(**generation_config) if generation_config else None
    safety = safety_settings or {
        HarmCategory.HARM_CATEGORY_HATE_SPEECH: HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE,
        HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE,
        HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE,
        HarmCategory.HARM_CATEGORY_HARASSMENT: HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE,
    }
    
    return GenerativeModel(
        model_name=model_name,
        generation_config=config,
        safety_settings=safety,
    )


def generate_content(
    model: Any,
    prompt: str | list[Any],
    stream: bool = False,
    **kwargs,
) -> Any:
    """Generate content using a model.
    
    Args:
        model: GenerativeModel instance
        prompt: Text prompt or list of parts (text, images, etc.)
        stream: Whether to stream the response
        **kwargs: Additional generation arguments
    
    Returns:
        Generated content response
    """
    if not _check_available():
        raise ImportError("google-generativeai not available")
    
    if stream:
        return model.generate_content(prompt, stream=True, **kwargs)
    return model.generate_content(prompt, **kwargs)


def start_chat(
    model: Any,
    history: list[dict[str, Any]] | None = None,
    **kwargs,
) -> Any:
    """Start a chat session.
    
    Args:
        model: GenerativeModel instance
        history: Chat history
        **kwargs: Additional arguments
    
    Returns:
        Chat session
    """
    if not _check_available():
        raise ImportError("google-generativeai not available")
    
    return model.start_chat(history=history or [], **kwargs)


def embed_content(
    model: str = "models/text-embedding-004",
    content: str | list[str] = "",
    task_type: str = "retrieval_document",
) -> Any:
    """Generate embeddings using Google AI.
    
    Args:
        model: Embedding model name
        content: Text or list of texts to embed
        task_type: Task type for embeddings
    
    Returns:
        Embedding response
    """
    if not _check_available():
        raise ImportError("google-generativeai not available")
    
    return genai.embed_content(model=model, content=content, task_type=task_type)


def list_models() -> list[str]:
    """List available models.
    
    Returns:
        List of model names
    """
    if not _check_available():
        raise ImportError("google-generativeai not available")
    
    return [m.name for m in genai.list_models()]


def google_ai_get_info() -> dict[str, Any]:
    """Return integration info for discovery/registry."""
    return {
        "name": "Google AI (Gemini)",
        "repo": "https://github.com/google-gemini/ai",
        "license": "Apache-2.0",
        "available": _GOOGLE_AI_AVAILABLE,
        "capabilities": [
            "configure_api",
            "create_model",
            "generate_content",
            "start_chat",
            "embed_content",
            "list_models",
        ],
        "models": [
            "gemini-1.5-pro",
            "gemini-1.5-flash",
            "gemini-1.0-pro",
            "models/text-embedding-004",
        ],
        "features": ["text_generation", "chat", "embeddings", "multimodal", "function_calling", "code_execution"],
    }


__all__ = [
    "configure_api",
    "create_model",
    "generate_content",
    "start_chat",
    "embed_content",
    "list_models",
    "google_ai_get_info",
]

_logger.info("Google AI integration loaded successfully")