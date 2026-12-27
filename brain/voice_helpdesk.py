"""Voice agent bridge + helpdesk toolkit for OKTIMAS.

Wave integration covering telephony/voice-agent and helpdesk/CRM repos:
voice: Faster-Whisper, LiveKit Agents, Pipecat, Piper TTS, Silero VAD,
  ElevenLabs SDK, Twilio, Asterisk, FreeSWITCH, Fonoster, Common Voice
helpdesk: Zammad, osTicket, GLPI, Frappe Helpdesk, FreeScout, Chatwoot,
  Botpress, Rasa, Typebot
crm: Twenty, EspoCRM, SuiteCRM, Frappe CRM, Odoo, Invoice Ninja

Integrated capabilities:
  - catalog() / find() — discovery of tracked projects
  - vad_gate — Silero-style energy VAD gating (pure python)
  - tts_route — pick TTS engine (piper/elevenlabs/coqui) by constraints
  - call_script — telephony IVR-ish call flow builder
  - ticket_triage — keyword priority triage for helpdesk tickets
  - crm_pick — choose CRM by requirement weights
  - register_capability / get_info — registry metadata

Original glue code only; upstream projects keep their licenses.
"""

from __future__ import annotations

import difflib
import logging
from typing import Any, Dict, List, Optional

_logger = logging.getLogger("oktimas.voice_helpdesk")

VOICE: Dict[str, Dict[str, str]] = {
    "faster-whisper": {"role": "Fast Whisper ASR (CTranslate2)", "license": "MIT", "url": "https://github.com/SYSTRAN/faster-whisper"},
    "livekit-agents": {"role": "Realtime voice agent framework", "license": "Apache-2.0", "url": "https://github.com/livekit/agents"},
    "pipecat": {"role": "Voice + multimodal agent pipelines", "license": "BSD-2", "url": "https://github.com/pipecat-ai/pipecat"},
    "piper": {"role": "Fast local neural TTS", "license": "MIT", "url": "https://github.com/rhasspy/piper"},
    "silero-vad": {"role": "Voice activity detection model", "license": "MIT", "url": "https://github.com/snakers4/silero-vad"},
    "elevenlabs-python": {"role": "ElevenLabs voice SDK", "license": "MIT", "url": "https://github.com/elevenlabs/elevenlabs-python"},
    "twilio-python": {"role": "Twilio API SDK (SMS/voice)", "license": "MIT", "url": "https://github.com/twilio/twilio-python"},
    "asterisk": {"role": "Open-source PBX/telephony", "license": "GPL-2", "url": "https://github.com/asterisk/asterisk"},
    "freeswitch": {"role": "Softswitch / media server", "license": "MPL-1.1", "url": "https://github.com/signalwire/freeswitch"},
    "fonoster": {"role": "Open-source telephony API", "license": "MIT", "url": "https://github.com/fonoster/fonoster"},
    "common-voice": {"role": "Mozilla crowd-sourced speech dataset", "license": "CC0", "url": "https://github.com/common-voice/common-voice"},
}

HELPDESK: Dict[str, Dict[str, str]] = {
    "zammad": {"role": "Web-based helpdesk/customer support", "license": "AGPL", "url": "https://github.com/zammad/zammad"},
    "osticket": {"role": "Classic ticket support system", "license": "GPL-2", "url": "https://github.com/osTicket/osTicket"},
    "glpi": {"role": "IT asset + service management", "license": "GPL-3", "url": "https://github.com/glpi-project/glpi"},
    "frappe-helpdesk": {"role": "Frappe-based helpdesk", "license": "AGPL", "url": "https://github.com/frappe/helpdesk"},
    "freescout": {"role": "Self-hosted help desk (email)", "license": "AGPL", "url": "https://github.com/freescout-helpdesk/freescout"},
    "chatwoot": {"role": "Customer conversation platform", "license": "MIT", "url": "https://github.com/chatwoot/chatwoot"},
    "botpress": {"role": "Chatbot builder platform", "license": "Botpress", "url": "https://github.com/botpress/botpress"},
    "rasa": {"role": "Open-source conversational AI", "license": "Apache-2.0", "url": "https://github.com/RasaHQ/rasa"},
    "typebot": {"role": "Conversational form builder", "license": "FSL", "url": "https://github.com/typebot-io/typebot.io"},
}

CRM: Dict[str, Dict[str, str]] = {
    "twenty": {"role": "Modern open-source CRM", "license": "AGPL", "url": "https://github.com/twentyhq/twenty"},
    "espocrm": {"role": "Flexible CRM with REST API", "license": "AGPL", "url": "https://github.com/espocrm/espocrm"},
    "suitecrm": {"role": "SugarCRM fork, mature CRM", "license": "AGPL", "url": "https://github.com/salesagility/SuiteCRM"},
    "frappe-crm": {"role": "Lightweight Frappe CRM", "license": "AGPL", "url": "https://github.com/frappe/crm"},
    "odoo": {"role": "Full ERP incl. CRM", "license": "LGPL", "url": "https://github.com/odoo/odoo"},
    "invoice-ninja": {"role": "Invoicing + payments", "license": "Invoice Ninja (EULA/ELv2-ish)", "url": "https://github.com/invoiceninja/invoiceninja"},
}


def catalog() -> Dict[str, Dict[str, Any]]:
    return {"voice": VOICE, "helpdesk": HELPDESK, "crm": CRM}


def find(query: str) -> List[Dict[str, Any]]:
    q = (query or "").lower().replace("_", "-")
    for table in (VOICE, HELPDESK, CRM):
        close = difflib.get_close_matches(q, table, n=1, cutoff=0.4)
        if close:
            item = dict(table[close[0]])
            item["key"] = close[0]
            return [item]
    return []


def vad_gate(rms_frames: List[float], threshold: float = 0.02) -> List[bool]:
    """Silero-style energy VAD gating (pure-python fallback).

    Args:
        rms_frames: RMS amplitude per audio frame.
        threshold: RMS threshold above which frame counts as speech.
    Returns:
        List of booleans (speech frames).
    """
    return [r >= threshold for r in rms_frames]


def tts_route(require_offline: bool = True, need_voice_clone: bool = False) -> Dict[str, Any]:
    """Pick TTS engine by constraints."""
    if require_offline and not need_voice_clone:
        return {"engine": "piper", "url": "https://github.com/rhasspy/piper", "offline": True}
    if need_voice_clone and not require_offline:
        return {"engine": "elevenlabs", "url": "https://github.com/elevenlabs/elevenlabs-python", "offline": False}
    if need_voice_clone and require_offline:
        return {"engine": "coqui-tts", "url": "https://github.com/coqui-ai/TTS", "offline": True}
    return {"engine": "edge-tts", "offline": False}


def call_script(steps: Optional[List[str]] = None) -> Dict[str, Any]:
    """Simple IVR/voice-agent call flow builder."""
    steps = steps or ["greet", "identify_intent", "route_or_answer", "confirm", "close"]
    return {
        "telephony_options": ["twilio", "asterisk", "freeswitch", "fonoster"],
        "asr": "faster-whisper",
        "vad": "silero-vad",
        "tts": "piper",
        "flow": steps,
    }


_URGENT = {"urgent", "asap", "critical", "down", "outage", "production", "billing", "refund", "legal"}
_HIGH = {"error", "broken", "fail", "crash", "slow", "login", "payment"}
_NORMAL = {"question", "how", "feature", "request", "info", "documentation"}


def ticket_triage(subject: str, body: str = "") -> Dict[str, Any]:
    """Keyword priority triage for helpdesk tickets."""
    text = ((subject or "") + " " + (body or "")).lower()
    words = set(text.split())
    if words & _URGENT:
        return {"priority": "urgent", "reason": "urgent keyword", "suggest": "zammad"}
    if words & _HIGH:
        return {"priority": "high", "reason": "severity keyword", "suggest": "chatwoot"}
    if words & _NORMAL:
        return {"priority": "normal", "reason": "informational", "suggest": "freescout"}
    return {"priority": "low", "reason": "no keyword", "suggest": "osticket"}


def crm_pick(needs: Dict[str, bool]) -> Dict[str, Any]:
    """Choose CRM by requirement flags."""
    if needs.get("erp"):
        return {"pick": "odoo", "url": CRM["odoo"]["url"]}
    if needs.get("invoicing"):
        return {"pick": "invoice-ninja", "url": CRM["invoice-ninja"]["url"]}
    if needs.get("modern_ui"):
        return {"pick": "twenty", "url": CRM["twenty"]["url"]}
    if needs.get("rest_api"):
        return {"pick": "espocrm", "url": CRM["espocrm"]["url"]}
    return {"pick": "suitecrm", "url": CRM["suitecrm"]["url"]}


def register_capability() -> Dict[str, Any]:
    return {
        "name": "voice_helpdesk_toolkit",
        "capabilities": ["catalog", "find", "vad_gate", "tts_route", "call_script", "ticket_triage", "crm_pick"],
        "voice_projects": len(VOICE),
        "helpdesk_projects": len(HELPDESK),
        "crm_projects": len(CRM),
        "available": True,
    }


def get_info() -> Dict[str, Any]:
    return {"module": "brain.voice_helpdesk", "available": True}
