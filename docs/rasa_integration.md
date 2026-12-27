# Local Rasa NLU adapter

The registered `rasa` tool supports a health check and Rasa's
`POST /model/parse` endpoint on a credential-free loopback service (default
`http://127.0.0.1:5005`). Parse text is capped at 16,384 characters and sent
only to the local Rasa instance. No model or server is installed or started by
the adapter; the local service must already be configured and running.
