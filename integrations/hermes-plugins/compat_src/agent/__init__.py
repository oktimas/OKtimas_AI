"""Compat shim package for hermes plugin host imports (OKTIMAS bridge).

Only ``agent.plugin_llm.PluginLlmTrustError`` is imported by upstream
evey-cache / evey-delegate-model.  The OKTIMAS bridge never restricts model
overrides, so this exception is simply never raised by our LLM adapter.
"""
