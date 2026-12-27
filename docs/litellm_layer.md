# LiteLLM integration

OKTIMAS uses LiteLLM's published Python package through a native adapter in
`brain/litellm_integration.py`; it does not vendor LiteLLM source. The upstream
repository is MIT-licensed outside its separately licensed enterprise content.

The adapter exposes:

- `litellm_get_info()` and `is_litellm_available()` for capability discovery.
- `create_litellm_client(model_name, **options)` for a lazy callable wrapping
  `litellm.completion`; creating it does not send a request.
- `litellm_chat(messages, model, **options)` and the `litellm` registry
  operation `op="chat"` for non-streaming completions.
- OKTIMAS memory add/search operations under the `litellm` namespace.

Install dependencies from the project manifests; the adapter never runs pip.
Configure provider credentials through LiteLLM's supported environment or
secret-vault mechanisms, not tool arguments or source code. A chat operation
sends its prompt to the selected provider and may incur provider charges; the
adapter itself makes no request until explicitly called. Streaming is available
through a returned low-level callable where supported, but not through the
registry chat operation.

The pinned environment currently records LiteLLM 1.111.0. No upstream
implementation files were copied, so no additional source attribution files
are required.
