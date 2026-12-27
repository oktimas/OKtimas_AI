# Local SGLang inference

The `sglang` registry tool supports `info`, `health`, `models`, `chat`, and
`generate` against a credential-free loopback HTTP server. The default endpoint
is `http://127.0.0.1:30000`; set `OKTIMAS_SGLANG_URL` only to a loopback URL.
No prompts are sent to remote hosts and no model downloads are initiated.

Chat/completion requires an explicit model ID. Prompts are limited to 16,384
characters, chat to 32 messages, model IDs to 256 characters, and generated
output to 2,048 tokens. Streaming and arbitrary request fields are disabled.
The adapter only calls SGLang's OpenAI-compatible API; a server and model must
be installed and started separately.
