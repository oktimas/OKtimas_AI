"""Compatibility wrapper around OKTIMAS's native LiteLLM adapter."""

from collections.abc import Mapping

from brain import litellm_integration


class LiteLLMConfig:
    def __init__(self, **kwargs):
        self.__dict__.update(kwargs)


class OKTIMAS_LiteLLM:
    def __init__(self, config=None):
        self.config = config or LiteLLMConfig()
        self.model_name = getattr(self.config, "model_name", None)
        self._initialized = False

    def initialize(self):
        if not litellm_integration.is_litellm_available():
            raise RuntimeError(
                "LiteLLM is not installed; install the project's declared dependencies first."
            )
        self._initialized = True
        return True

    def _chat(self, message, model=None, context=None, allow_network=False):
        allowed = allow_network is True or str(allow_network).strip().lower() == "true"
        if not allowed:
            raise ValueError("external LiteLLM provider call blocked; set allow_network=true only after explicit approval + privacy/cost review")
        if not self._initialized:
            self.initialize()
        selected_model = model or self.model_name
        if not selected_model:
            raise ValueError("Configure a LiteLLM model before sending a chat request")

        messages = []
        if context:
            messages.append({"role": "system", "content": str(context)})
        messages.append({"role": "user", "content": message})
        response = litellm_integration.litellm_chat(messages, selected_model)
        choices = response.get("choices")
        if not isinstance(choices, list) or not choices:
            raise RuntimeError("LiteLLM response did not contain any choices")
        choice = choices[0]
        if not isinstance(choice, Mapping):
            raise RuntimeError("LiteLLM response contained an invalid choice")
        response_message = choice.get("message")
        if not isinstance(response_message, Mapping) or "content" not in response_message:
            raise RuntimeError("LiteLLM response choice did not contain message content")
        return response_message["content"]

    def chat(self, message, model=None, allow_network=False):
        return self._chat(message, model=model, allow_network=allow_network)

    def generate_response(self, message, context=None, allow_network=False):
        return self._chat(message, context=context, allow_network=allow_network)

    def command_handler(self, command, args=None):
        command = command.lower().strip()
        if command == "litellm status":
            return "LiteLLM initialized" if self._initialized else "LiteLLM not initialized"
        if command == "litellm chat" and args:
            return self.chat(args.get("message", ""), args.get("model"), allow_network=args.get("allow_network", False))
        return f"Unknown command: {command}"

    def get_status(self):
        return {
            "framework": "LiteLLM",
            "available": litellm_integration.is_litellm_available(),
            "initialized": self._initialized,
            "model_name": self.model_name,
        }

    def get_help_text(self):
        return "LiteLLM integration for OKTIMAS agent system."
