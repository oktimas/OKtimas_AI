# Voice agent SDK adapters

The [LiveKit Agents](https://github.com/livekit/agents) repository is
Apache-2.0 licensed. [Pipecat](https://github.com/pipecat-ai/pipecat) is
BSD-2-Clause licensed. OKTIMAS vendors neither SDK and does not claim that a
service or voice pipeline is running just because a client package is
installed.

Install optional SDKs separately:

```powershell
python -m pip install ".[livekit]"
python -m pip install ".[pipecat]"
```

Registered tools `livekit_agents` and `pipecat` report package metadata and
provide namespaced memory add/search through OKTIMAS. Starting calls, sending
audio to a hosted provider, joining rooms, and constructing an operational
voice pipeline are not exposed by these metadata/memory adapters.
