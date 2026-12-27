# n8n integration status

Upstream n8n is a Node.js workflow automation platform distributed under its
Sustainable Use License 1.0; `.ee` files require an Enterprise License. Its
terms limit use to internal business or personal/non-commercial purposes and
restrict distribution. Compatibility with a distributable or commercial
OKTIMAS product has not been established.

No n8n source is vendored. The Python `n8n` import is not a valid test for
whether an n8n server is installed, and a previous workflow-creation stub did
not contact a server or create a workflow. OKTIMAS now reports the actual
license status and fails explicitly instead of claiming workflow success.
The existing OKTIMAS memory helpers are local memory operations, not n8n
features.

Workflow API integration remains withheld until license compatibility is
resolved. A real integration would require a configured n8n instance and an
approved authentication provider; no credentials are accepted here.
