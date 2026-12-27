"""Curated specs for Hassan's tenth list (210 rows, 2026-12-16) — generated.

Source: `brain/data/empire_user_list_210.txt` resolved against live GitHub in
`brain/data/empire_batch_210_status.json`.  192 of the 210 rows were integrated
by earlier lists and are never re-integrated; the 18 rows below are the ones
that are genuinely new.  SPECS[num] = (domain, summary).
"""
from __future__ import annotations

LIST_ID = "210"
COUNT = 18

SPECS = {
    27: ('browser-automation', 'midscene — AI UI automation for web/mobile pages: natural-language action chain, visual grounding and assertion snapshots instead of brittle selectors.'),
    34: ('desktop-automation', 'xdotool — X11 window/keyboard/mouse automation CLI: action plan, window map and selector strategy for Linux desktops (also the backend many GUI agents use).'),
    36: ('sandbox-runtime', 'e2b desktop — sandboxed virtual desktop for computer-use agents: sandbox plan, isolation check and exec/mount/egress policy for untrusted GUI work.'),
    37: ('computer-use', 'OpenAdapt — GUI process automation learned from screen recordings: computer plan, action check and vision budget over real desktop sessions.'),
    38: ('computer-use', 'MobileAgent — multimodal phone GUI agent: screenshot perception, tap/type action check and vision budget for Android/iOS apps.'),
    39: ('computer-use', 'AppAgent — LLM multimodal agent that operates smartphone apps through the accessibility tree and screenshots: plan, action check, vision budget.'),
    40: ('computer-use', 'droidrun (mobilerun) — Android device automation agents over ADB: computer plan, action check and vision budget across apps.'),
    41: ('benchmark', 'android_world — 116-task Android agent benchmark: deterministic grading, report roll-up, needle retrieval and score normalization.'),
    46: ('mcp-server', 'awesome-mcp-servers (appcypher, archived) — curated MCP server catalogue: tool surface review, risk review and argument plan. Upstream states no licence, so this row is attribution-only: no upstream text or code is copied.'),
    79: ('markdown-render', 'marp — markdown-to-slide-deck toolchain: render plan, AST audit and safety check for decks that must look identical everywhere.'),
    88: ('audio', 'audiocraft — MusicGen / AudioGen music and sound generation: audio features, stem plan and TTS/ASR plan for generated audio assets.'),
    91: ('ui-visual', 'screenshot-to-code — screenshot/design-to-code generation: visual plan, snapshot policy and visual diff check for UI reproductions.'),
    105: ('i18n', 'LibreTranslate — self-hosted machine translation API: l10n plan, locale check and locale matrix. AGPL-3.0: attribution only, upstream code is never copied.'),
    106: ('i18n', 'argos-translate — offline neural translation (OpenNMT stack): l10n plan, locale check and locale matrix for no-network translation.'),
    112: ('voice-stack', 'vocode-core — real-time voice agent framework (telephony, STT/TTS streaming): ASR plan, TTS plan, wakeword plan and assistant latency plan.'),
    124: ('e-invoicing-tax', 'InvoiceShelf — self-hosted invoicing and expense app: invoice format, ID check, tax calc and FX convert. AGPL-3.0: attribution only, no upstream code copied.'),
    136: ('data-profiling', 'OpenRefine — data cleaning and wrangling workbench: table profiling, EDA report and outlier scan before any transform is trusted.'),
    196: ('benchmark', 'BrowserGym — web-agent gym and benchmark environment: deterministic grading, report roll-up, needle retrieval and score normalization.'),
}
