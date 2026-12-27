"""Guardrails AI integration — cross-agent shared brain (Wave 9).

Wraps the Guardrails AI library so any agent can:
- Create guards from Pydantic, RAIL strings, or raw validator lists
- Validate LLM outputs with sync/async APIs
- Register custom validators
- Manage a shared in-memory registry of guards
- Access a tiny memory shim for guard-related facts
"""

from __future__ import annotations

import logging
import os
import sys
from importlib.metadata import version as get_version
from typing import Any, Callable, Dict, List, Optional, Type, Union

# Lazy-load guardrails on first use to avoid import-time cost
# Disable OTEL tracing to prevent hanging on import
os.environ["OTEL_SDK_DISABLED"] = "1"
os.environ["OTEL_EXPORTER_OTLP_TRACES_ENDPOINT"] = ""
_GUARDRAILS_AVAILABLE = False
_guardrails_module = None
_Guard = None
_AsyncGuard = None
_Validator = None
_Refrain = None
_ReAsk = None
_Filter = None
_BaseModel = None
_register_validator = None
_validators_registry = None
_PassResult = None
_FailResult = None
_ValidationResult = None


def _ensure_guardrails_loaded() -> bool:
    """Lazy-load Guardrails AI library on first use."""
    global _GUARDRAILS_AVAILABLE, _guardrails_module, _Guard, _AsyncGuard, _Validator
    global _Refrain, _ReAsk, _Filter, _BaseModel, _register_validator, _validators_registry
    global _PassResult, _FailResult, _ValidationResult
    
    if _GUARDRAILS_AVAILABLE:
        return True
    
    try:
        import guardrails
        from guardrails import Guard, AsyncGuard, Validator
        from guardrails.actions import Refrain, ReAsk, Filter
        from pydantic import BaseModel
        from guardrails.validator_base import (
            register_validator,
            validators_registry,
            PassResult,
            FailResult,
            ValidationResult,
        )
        
        _guardrails_module = guardrails
        _Guard = Guard
        _AsyncGuard = AsyncGuard
        _Validator = Validator
        _Refrain = Refrain
        _ReAsk = ReAsk
        _Filter = Filter
        _BaseModel = BaseModel
        _register_validator = register_validator
        _validators_registry = validators_registry
        _PassResult = PassResult
        _FailResult = FailResult
        _ValidationResult = ValidationResult
        
        _GUARDRAILS_AVAILABLE = True
        return True
    except ImportError:
        _GUARDRAILS_AVAILABLE = False
        return False


def is_guardrails_available() -> bool:
    """Check if Guardrails AI is available in the current environment."""
    return _ensure_guardrails_loaded()


_logger = logging.getLogger("oktimas.guardrails")

# Global registry for created guards
_GUARD_REGISTRY: Dict[str, Any] = {}
_ASYNC_GUARD_REGISTRY: Dict[str, Any] = {}


def guardrails_get_info() -> dict:
    """Return Guardrails AI integration info for discovery/registry."""
    # Ensure lazy loading is triggered
    _ensure_guardrails_loaded()

    capabilities = [
        "guardrails_memory_add",
        "guardrails_memory_search",
    ]
    if _GUARDRAILS_AVAILABLE:
        capabilities.extend([
            "guardrails_create_guard_from_pydantic",
            "guardrails_create_guard_from_rail",
            "guardrails_create_guard_from_string",
            "guardrails_create_async_guard",
            "guardrails_validate",
            "guardrails_validate_async",
            "guardrails_register_validator",
            "guardrails_list_validators",
            "guardrails_get_guard",
            "guardrails_get_async_guard",
            "guardrails_list_guards",
            "guardrails_remove_guard",
        ])

    version = "unknown"
    if _GUARDRAILS_AVAILABLE:
        try:
            version = get_version("guardrails-ai")
        except Exception:
            pass

    return {
        "name": "Guardrails AI",
        "version": version,
        "repo": "https://github.com/guardrails-ai/guardrails",
        "license": "Apache-2.0",
        "description": "Guardrails AI integration for OKTIMAS shared brain",
        "available": _GUARDRAILS_AVAILABLE,
        "capabilities": capabilities,
    }

# ===== Memory Shim =====

def _memory_layer():
    """Try to import and return the OKTIMAS memory layer."""
    try:
        import brain.memory_layer as ml
        return ml
    except ImportError:
        return None


def guardrails_memory_add(text: str, namespace: str = "guardrails") -> str:
    """Add a fact to OKTIMAS memory under the guardrails namespace."""
    ml = _memory_layer()
    if not ml:
        return "❌ Memory layer not available"
    return ml.mem_add(text, ns=namespace)


def guardrails_memory_search(query: str, namespace: str = "guardrails", top_k: int = 5, k: int = None) -> List[Dict]:
    """Search OKTIMAS memory for guardrails-related facts."""
    if k is not None:
        top_k = k
    ml = _memory_layer()
    if not ml:
        return []
    result = ml.mem_search(query, ns=namespace, k=top_k) or ""
    # Parse the string result into a list of dicts
    if isinstance(result, str):
        if "Koi match nahi" in result:
            return []
        lines = result.strip().split('\n')
        parsed = []
        for line in lines[1:]:  # Skip the "🔎 N results:" header
            if ']' in line and ':' in line:
                # Format: "  M-44 [gr_test] 1.10: Guardrails AI test entry..."
                parts = line.split(']', 1)
                if len(parts) == 2:
                    id_ns = parts[0].strip()  # "  M-44 [gr_test"
                    rest = parts[1].strip()   # "1.10: Guardrails AI test entry..."
                    score_text = rest.split(':', 1)
                    if len(score_text) == 2:
                        score = float(score_text[0].strip())
                        text = score_text[1].strip()
                        # Parse id and namespace from id_ns
                        id_match = id_ns.split('[')
                        if len(id_match) == 2:
                            mem_id = id_match[0].strip()  # "M-44"
                            mem_ns = id_match[1].strip()  # "gr_test"
                            parsed.append({
                                "id": mem_id,
                                "namespace": mem_ns,
                                "score": score,
                                "text": text
                            })
        return parsed
    return result if isinstance(result, list) else []


# ===== Guard Creation =====

def guardrails_create_guard_from_pydantic(
    output_class: Type,
    guard_name: Optional[str] = None,
    **kwargs,
) -> str:
    """Create a Guard from a Pydantic model class."""
    if not _ensure_guardrails_loaded():
        raise RuntimeError("Guardrails AI not available. Install with: pip install guardrails-ai")
    guard = _Guard.from_pydantic(output_class=output_class, **kwargs)
    name = guard_name or f"pydantic_guard_{len(_GUARD_REGISTRY)}"
    _GUARD_REGISTRY[name] = guard
    return name


def guardrails_create_guard_from_rail(
    rail_string: str,
    guard_name: Optional[str] = None,
    **kwargs,
) -> str:
    """Create a Guard from a RAIL string specification."""
    if not _ensure_guardrails_loaded():
        raise RuntimeError("Guardrails AI not available. Install with: pip install guardrails-ai")
    guard = _Guard.from_rail(rail_string=rail_string, **kwargs)
    name = guard_name or f"rail_guard_{len(_GUARD_REGISTRY)}"
    _GUARD_REGISTRY[name] = guard
    return name


def guardrails_create_guard_from_string(
    validators: List[Any],
    guard_name: Optional[str] = None,
    **kwargs,
) -> str:
    """Create a Guard from a list of validators."""
    if not _ensure_guardrails_loaded():
        raise RuntimeError("Guardrails AI not available. Install with: pip install guardrails-ai")
    guard = _Guard(validators=validators, **kwargs)
    name = guard_name or f"string_guard_{len(_GUARD_REGISTRY)}"
    _GUARD_REGISTRY[name] = guard
    return name


def guardrails_create_async_guard(
    output_class: Type = None,
    validators: List[Any] = None,
    rail_string: str = None,
    guard_name: Optional[str] = None,
    **kwargs,
) -> str:
    """Create an AsyncGuard from Pydantic model, validators list, or RAIL string."""
    if not _ensure_guardrails_loaded():
        raise RuntimeError("Guardrails AI not available. Install with: pip install guardrails-ai")
    
    if output_class is not None:
        guard = _AsyncGuard.from_pydantic(output_class=output_class, **kwargs)
    elif validators is not None:
        guard = _AsyncGuard(validators=validators, **kwargs)
    elif rail_string is not None:
        guard = _AsyncGuard.from_rail(rail_string=rail_string, **kwargs)
    else:
        raise ValueError("Must provide one of: output_class, validators, or rail_string")
    
    name = guard_name or f"async_guard_{len(_ASYNC_GUARD_REGISTRY)}"
    _ASYNC_GUARD_REGISTRY[name] = guard
    return name


# ===== Validation =====

def guardrails_validate(
    guard_name: str,
    llm_output: Any,
    **kwargs,
) -> Dict[str, Any]:
    """Validate LLM output using a registered Guard (sync)."""
    if not _ensure_guardrails_loaded():
        raise RuntimeError("Guardrails AI not available")
    if guard_name not in _GUARD_REGISTRY:
        raise KeyError(f"Guard '{guard_name}' not found in registry")
    guard = _GUARD_REGISTRY[guard_name]
    result = guard.validate(llm_output, **kwargs)
    return {
        "validation_passed": result.validation_passed,
        "validated_output": result.validated_output,
        "error": result.error,
        "reasks": result.reasks,
    }


def guardrails_validate_async(
    guard_name: str,
    llm_output: Any,
    **kwargs,
) -> Dict[str, Any]:
    """Validate LLM output using a registered AsyncGuard (async)."""
    if not _ensure_guardrails_loaded():
        raise RuntimeError("Guardrails AI not available")
    if guard_name not in _ASYNC_GUARD_REGISTRY:
        raise KeyError(f"AsyncGuard '{guard_name}' not found in registry")
    guard = _ASYNC_GUARD_REGISTRY[guard_name]
    # Note: caller must await this
    return guard.validate(llm_output, **kwargs)


# ===== Validator Registration =====

def guardrails_register_validator(
    name: str,
    validator_class: Type,
    data_type: Optional[str] = None,
) -> bool:
    """Register a custom validator with Guardrails AI."""
    if not _ensure_guardrails_loaded():
        raise RuntimeError("Guardrails AI not available")
    try:
        _register_validator(name=name, data_type=data_type)(validator_class)
        return True
    except Exception as e:
        _logger.error(f"Failed to register validator '{name}': {e}")
        return False


def guardrails_list_validators() -> List[Dict]:
    """List all registered validators."""
    if not _ensure_guardrails_loaded():
        raise RuntimeError("Guardrails AI not available")
    try:
        validators = []
        for name, info in _validators_registry.items():
            validators.append({
                "name": name,
                "id": name,
                "data_type": getattr(info, "data_type", None),
                "class": info.__name__ if hasattr(info, "__name__") else str(info),
            })
        return validators
    except Exception as e:
        _logger.error(f"Failed to list validators: {e}")
        return []


def guardrails_get_validator(name: str) -> Optional[Type]:
    """Get a validator class by name."""
    if not _ensure_guardrails_loaded():
        raise RuntimeError("Guardrails AI not available")
    return _validators_registry.get(name)


# ===== Guard Management =====

def guardrails_get_guard(name: str) -> Optional[Any]:
    """Get a registered Guard by name."""
    return _GUARD_REGISTRY.get(name)


def guardrails_get_async_guard(name: str) -> Optional[Any]:
    """Get a registered AsyncGuard by name."""
    return _ASYNC_GUARD_REGISTRY.get(name)


def guardrails_list_guards() -> Dict[str, List[str]]:
    """List all registered guards."""
    return {
        "sync": list(_GUARD_REGISTRY.keys()),
        "async": list(_ASYNC_GUARD_REGISTRY.keys()),
    }


def guardrails_remove_guard(name: str) -> bool:
    """Remove a guard from the registry."""
    if name in _GUARD_REGISTRY:
        del _GUARD_REGISTRY[name]
        return True
    if name in _ASYNC_GUARD_REGISTRY:
        del _ASYNC_GUARD_REGISTRY[name]
        return True
    return False