"""Minimal host shim: ``agent.plugin_llm.PluginLlmTrustError``.

Upstream hermes plugins ``evey-cache`` and ``evey-delegate-model`` import this
exception from the Hermes host's ``agent.plugin_llm`` module.  In OKTIMAS the
LLM bridge calls the active OKTIMAS model and does not enforce per-model
grants, so the exception is defined for import compatibility only.
"""


class PluginLlmTrustError(Exception):
    """Raised by Hermes when a model override is not allowed (never by OKTIMAS)."""
