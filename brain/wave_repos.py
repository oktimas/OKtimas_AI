"""Lazy registry for repos 151-300 (generated).

Har entry ek optional bridge hai: package installed ho (ya service endpoint
configured ho) to kaam karta hai, warna honest "not available" deta hai.
Modules on-demand import hote hain — startup budget par bojh nahi.
"""

from __future__ import annotations

import importlib

BEGIN_MARKER = "BEGIN WAVE 151-300"

REGISTRY = {
    'saleor': {'num': 151, 'name': 'Saleor', 'repo': 'https://github.com/saleor/saleor', 'license': 'BSD-3-Clause', 'package': 'saleor', 'env': 'SALEOR_API_URL', 'kind': 'api', 'desc': 'Headless GraphQL commerce platform; catalog/order API operations.'},
    'medusa': {'num': 152, 'name': 'Medusa', 'repo': 'https://github.com/medusajs/medusa', 'license': 'MIT', 'package': '', 'env': 'MEDUSA_BACKEND_URL', 'kind': 'api', 'desc': 'Headless commerce backend (Node.js); admin/store REST operations.'},
    'hummingbot': {'num': 153, 'name': 'Hummingbot', 'repo': 'https://github.com/hummingbot/hummingbot', 'license': 'Apache-2.0', 'package': 'hummingbot', 'env': '', 'kind': 'py', 'desc': 'Market-making/arbitrage bot framework; strategy helpers, paper mode only.'},
    'freqtrade': {'num': 154, 'name': 'Freqtrade', 'repo': 'https://github.com/freqtrade/freqtrade', 'license': 'GPL-3.0', 'package': 'freqtrade', 'env': '', 'kind': 'py', 'desc': 'Crypto trading bot; strategy inspection and dry-run hooks (no live trading).'},
    'qlib': {'num': 155, 'name': 'Qlib', 'repo': 'https://github.com/microsoft/qlib', 'license': 'MIT', 'package': 'pyqlib', 'env': '', 'kind': 'py', 'desc': 'Quant research platform; data handlers and model workflows.'},
    'zipline_reloaded': {'num': 156, 'name': 'Zipline Reloaded', 'repo': 'https://github.com/stefan-jansen/zipline-reloaded', 'license': 'Apache-2.0', 'package': 'zipline-reloaded', 'env': '', 'kind': 'py', 'desc': 'Event-driven backtesting engine (community fork).'},
    'backtrader': {'num': 157, 'name': 'Backtrader', 'repo': 'https://github.com/mementum/backtrader', 'license': 'GPL-3.0', 'package': 'backtrader', 'env': '', 'kind': 'py', 'desc': 'Backtesting and live trading framework.'},
    'vectorbt': {'num': 158, 'name': 'VectorBT', 'repo': 'https://github.com/polakowo/vectorbt', 'license': 'Apache-2.0', 'package': 'vectorbt', 'env': '', 'kind': 'py', 'desc': 'Vectorised backtesting and portfolio analytics.'},
    'lean': {'num': 159, 'name': 'LEAN', 'repo': 'https://github.com/QuantConnect/Lean', 'license': 'Apache-2.0', 'package': '', 'env': 'LEAN_API_URL', 'kind': 'api', 'desc': 'QuantConnect LEAN engine (C#/.NET); CLI or local API bridge.'},
    'riskfolio': {'num': 160, 'name': 'Riskfolio-Lib', 'repo': 'https://github.com/dcajasn/Riskfolio-Lib', 'license': 'BSD-3-Clause', 'package': 'Riskfolio-Lib', 'env': '', 'kind': 'py', 'desc': 'Portfolio optimisation and risk-parity models.'},
    'pyportfolioopt': {'num': 161, 'name': 'PyPortfolioOpt', 'repo': 'https://github.com/robertmartin8/PyPortfolioOpt', 'license': 'MIT', 'package': 'PyPortfolioOpt', 'env': '', 'kind': 'py', 'desc': 'Mean-variance, Black-Litterman and HRP optimisers.'},
    'quantlib': {'num': 162, 'name': 'QuantLib', 'repo': 'https://github.com/lballabio/QuantLib', 'license': 'BSD-3-Clause', 'package': 'QuantLib', 'env': '', 'kind': 'py', 'desc': 'Derivatives pricing and risk library.'},
    'ccxt': {'num': 163, 'name': 'CCXT', 'repo': 'https://github.com/ccxt/ccxt', 'license': 'MIT', 'package': 'ccxt', 'env': '', 'kind': 'py', 'desc': 'Unified crypto exchange API.'},
    'yfinance': {'num': 164, 'name': 'yfinance', 'repo': 'https://github.com/ranaroussi/yfinance', 'license': 'Apache-2.0', 'package': 'yfinance', 'env': '', 'kind': 'py', 'desc': 'Yahoo Finance market data downloader.'},
    'tradingagents': {'num': 165, 'name': 'TradingAgents', 'repo': 'https://github.com/TauricResearch/TradingAgents', 'license': 'Apache-2.0', 'package': '', 'env': 'TRADINGAGENTS_DIR', 'kind': 'api', 'desc': 'Multi-agent trading research framework (research only).'},
    'ai_hedge_fund': {'num': 166, 'name': 'AI Hedge Fund', 'repo': 'https://github.com/virattt/ai-hedge-fund', 'license': 'MIT', 'package': '', 'env': 'AI_HEDGE_FUND_DIR', 'kind': 'api', 'desc': 'Multi-agent investing research simulation (paper only).'},
    'tesseract': {'num': 167, 'name': 'Tesseract', 'repo': 'https://github.com/tesseract-ocr/tesseract', 'license': 'Apache-2.0', 'package': 'pytesseract', 'env': 'TESSERACT_BIN', 'kind': 'py', 'desc': 'OCR engine wrapper; needs the native tesseract binary.'},
    'paddleocr': {'num': 168, 'name': 'PaddleOCR', 'repo': 'https://github.com/PaddlePaddle/PaddleOCR', 'license': 'Apache-2.0', 'package': 'paddleocr', 'env': '', 'kind': 'py', 'desc': 'Multilingual OCR detection/recognition.'},
    'easyocr': {'num': 169, 'name': 'EasyOCR', 'repo': 'https://github.com/JaidedAI/EasyOCR', 'license': 'Apache-2.0', 'package': 'easyocr', 'env': '', 'kind': 'py', 'desc': 'Deep-learning OCR for 80+ languages.'},
    'doctr': {'num': 170, 'name': 'docTR', 'repo': 'https://github.com/mindee/doctr', 'license': 'Apache-2.0', 'package': 'python-doctr', 'env': '', 'kind': 'py', 'desc': 'Document text recognition pipeline.'},
    'marker': {'num': 171, 'name': 'Marker', 'repo': 'https://github.com/VikParuchuri/marker', 'license': 'GPL-3.0', 'package': 'marker-pdf', 'env': '', 'kind': 'py', 'desc': 'PDF to markdown conversion pipeline.'},
    'surya': {'num': 172, 'name': 'Surya', 'repo': 'https://github.com/VikParuchuri/surya', 'license': 'GPL-3.0', 'package': 'surya-ocr', 'env': '', 'kind': 'py', 'desc': 'OCR, layout and reading-order models.'},
    'invoice2data': {'num': 173, 'name': 'invoice2data', 'repo': 'https://github.com/invoice-x/invoice2data', 'license': 'MIT', 'package': 'invoice2data', 'env': '', 'kind': 'py', 'desc': 'Template-based invoice PDF data extraction.'},
    'prophet': {'num': 174, 'name': 'Prophet', 'repo': 'https://github.com/facebook/prophet', 'license': 'MIT', 'package': 'prophet', 'env': '', 'kind': 'py', 'desc': 'Additive time-series forecasting.'},
    'statsforecast': {'num': 175, 'name': 'StatsForecast', 'repo': 'https://github.com/Nixtla/statsforecast', 'license': 'Apache-2.0', 'package': 'statsforecast', 'env': '', 'kind': 'py', 'desc': 'Fast statistical forecasting models.'},
    'darts': {'num': 176, 'name': 'Darts', 'repo': 'https://github.com/unit8co/darts', 'license': 'Apache-2.0', 'package': 'darts', 'env': '', 'kind': 'py', 'desc': 'Unified time-series forecasting library.'},
    'sktime': {'num': 177, 'name': 'sktime', 'repo': 'https://github.com/sktime/sktime', 'license': 'BSD-3-Clause', 'package': 'sktime', 'env': '', 'kind': 'py', 'desc': 'Time-series ML framework.'},
    'gluonts': {'num': 178, 'name': 'GluonTS', 'repo': 'https://github.com/awslabs/gluonts', 'license': 'Apache-2.0', 'package': 'gluonts', 'env': '', 'kind': 'py', 'desc': 'Probabilistic time-series modelling.'},
    'chronos': {'num': 179, 'name': 'Chronos', 'repo': 'https://github.com/amazon-science/chronos-forecasting', 'license': 'Apache-2.0', 'package': 'chronos-forecasting', 'env': '', 'kind': 'py', 'desc': 'Pretrained time-series foundation models.'},
    'timesfm': {'num': 180, 'name': 'TimesFM', 'repo': 'https://github.com/google-research/timesfm', 'license': 'Apache-2.0', 'package': 'timesfm', 'env': '', 'kind': 'py', 'desc': 'Google time-series foundation model inference.'},
    'scikit_learn': {'num': 181, 'name': 'scikit-learn', 'repo': 'https://github.com/scikit-learn/scikit-learn', 'license': 'BSD-3-Clause', 'package': 'scikit-learn', 'env': '', 'kind': 'py', 'desc': 'Classic ML estimators and pipelines.'},
    'xgboost': {'num': 182, 'name': 'XGBoost', 'repo': 'https://github.com/dmlc/xgboost', 'license': 'Apache-2.0', 'package': 'xgboost', 'env': '', 'kind': 'py', 'desc': 'Gradient boosted trees.'},
    'lightgbm': {'num': 183, 'name': 'LightGBM', 'repo': 'https://github.com/microsoft/LightGBM', 'license': 'MIT', 'package': 'lightgbm', 'env': '', 'kind': 'py', 'desc': 'Leaf-wise gradient boosting.'},
    'pandas': {'num': 184, 'name': 'pandas', 'repo': 'https://github.com/pandas-dev/pandas', 'license': 'BSD-3-Clause', 'package': 'pandas', 'env': '', 'kind': 'py', 'desc': 'Dataframes and time-series tooling.'},
    'polars': {'num': 185, 'name': 'Polars', 'repo': 'https://github.com/pola-rs/polars', 'license': 'MIT', 'package': 'polars', 'env': '', 'kind': 'py', 'desc': 'Fast columnar dataframe engine.'},
    'duckdb': {'num': 186, 'name': 'DuckDB', 'repo': 'https://github.com/duckdb/duckdb', 'license': 'MIT', 'package': 'duckdb', 'env': '', 'kind': 'py', 'desc': 'In-process analytical SQL database.'},
    'dbt_core': {'num': 187, 'name': 'dbt', 'repo': 'https://github.com/dbt-labs/dbt-core', 'license': 'Apache-2.0', 'package': 'dbt-core', 'env': '', 'kind': 'py', 'desc': 'SQL transformation framework.'},
    'metabase': {'num': 188, 'name': 'Metabase', 'repo': 'https://github.com/metabase/metabase', 'license': 'AGPL-3.0', 'package': '', 'env': 'METABASE_BASE_URL', 'kind': 'api', 'desc': 'Self-hosted BI dashboards via API.'},
    'superset': {'num': 189, 'name': 'Superset', 'repo': 'https://github.com/apache/superset', 'license': 'Apache-2.0', 'package': '', 'env': 'SUPERSET_BASE_URL', 'kind': 'api', 'desc': 'Apache BI platform via REST API.'},
    'redash': {'num': 190, 'name': 'Redash', 'repo': 'https://github.com/getredash/redash', 'license': 'BSD-2-Clause', 'package': '', 'env': 'REDASH_BASE_URL', 'kind': 'api', 'desc': 'BI dashboards and saved queries via API.'},
    'grafana': {'num': 191, 'name': 'Grafana', 'repo': 'https://github.com/grafana/grafana', 'license': 'AGPL-3.0', 'package': '', 'env': 'GRAFANA_BASE_URL', 'kind': 'api', 'desc': 'Dashboards and alerting via HTTP API.'},
    'twenty_crm': {'num': 192, 'name': 'Twenty', 'repo': 'https://github.com/twentyhq/twenty', 'license': 'AGPL-3.0', 'package': '', 'env': 'TWENTY_BASE_URL', 'kind': 'api', 'desc': 'Open CRM; GraphQL/REST records API.'},
    'frappe_crm': {'num': 193, 'name': 'Frappe CRM', 'repo': 'https://github.com/frappe/crm', 'license': 'AGPL-3.0', 'package': '', 'env': 'FRAPPE_CRM_URL', 'kind': 'api', 'desc': 'Frappe CRM; lead/deal REST operations.'},
    'frappe_helpdesk': {'num': 194, 'name': 'Frappe Helpdesk', 'repo': 'https://github.com/frappe/helpdesk', 'license': 'AGPL-3.0', 'package': '', 'env': 'FRAPPE_HELPDESK_URL', 'kind': 'api', 'desc': 'Frappe helpdesk; ticket REST operations.'},
    'espocrm': {'num': 195, 'name': 'EspoCRM', 'repo': 'https://github.com/espocrm/espocrm', 'license': 'AGPL-3.0', 'package': '', 'env': 'ESPOCRM_BASE_URL', 'kind': 'api', 'desc': 'CRM REST API.'},
    'chatwoot': {'num': 196, 'name': 'Chatwoot', 'repo': 'https://github.com/chatwoot/chatwoot', 'license': 'MIT', 'package': '', 'env': 'CHATWOOT_BASE_URL', 'kind': 'api', 'desc': 'Support inbox and conversation API.'},
    'cal_com': {'num': 197, 'name': 'Cal.com', 'repo': 'https://github.com/calcom/cal.com', 'license': 'AGPL-3.0', 'package': '', 'env': 'CALCOM_BASE_URL', 'kind': 'api', 'desc': 'Scheduling API for bookings.'},
    'mautic': {'num': 198, 'name': 'Mautic', 'repo': 'https://github.com/mautic/mautic', 'license': 'GPL-3.0', 'package': '', 'env': 'MAUTIC_BASE_URL', 'kind': 'api', 'desc': 'Marketing automation REST API.'},
    'listmonk': {'num': 199, 'name': 'Listmonk', 'repo': 'https://github.com/knadh/listmonk', 'license': 'AGPL-3.0', 'package': '', 'env': 'LISTMONK_BASE_URL', 'kind': 'api', 'desc': 'Newsletter and mailing-list API.'},
    'posthog': {'num': 200, 'name': 'PostHog', 'repo': 'https://github.com/PostHog/posthog', 'license': 'MIT', 'package': 'posthog', 'env': 'POSTHOG_API_KEY', 'kind': 'py', 'desc': 'Product analytics capture and query.'},
    'zammad': {'num': 201, 'name': 'Zammad', 'repo': 'https://github.com/zammad/zammad', 'license': 'AGPL-3.0', 'package': '', 'env': 'ZAMMAD_BASE_URL', 'kind': 'api', 'desc': 'Helpdesk ticket API.'},
    'rasa': {'num': 202, 'name': 'Rasa', 'repo': 'https://github.com/RasaHQ/rasa', 'license': 'Apache-2.0', 'package': 'rasa', 'env': 'RASA_BASE_URL', 'kind': 'py', 'desc': 'Conversational NLU and dialogue server client.'},
    'botpress': {'num': 203, 'name': 'Botpress', 'repo': 'https://github.com/botpress/botpress', 'license': 'MIT', 'package': '', 'env': 'BOTPRESS_URL', 'kind': 'api', 'desc': 'Chatbot platform bot/conversation API.'},
    'formbricks': {'num': 204, 'name': 'Formbricks', 'repo': 'https://github.com/formbricks/formbricks', 'license': 'AGPL-3.0', 'package': '', 'env': 'FORMBRICKS_BASE_URL', 'kind': 'api', 'desc': 'Survey and feedback API.'},
    'whisper': {'num': 205, 'name': 'Whisper', 'repo': 'https://github.com/openai/whisper', 'license': 'MIT', 'package': 'openai-whisper', 'env': '', 'kind': 'py', 'desc': 'Speech recognition (local weights needed).'},
    'faster_whisper': {'num': 206, 'name': 'faster-whisper', 'repo': 'https://github.com/SYSTRAN/faster-whisper', 'license': 'MIT', 'package': 'faster-whisper', 'env': '', 'kind': 'py', 'desc': 'CTranslate2 Whisper inference.'},
    'coqui_tts': {'num': 207, 'name': 'Coqui TTS', 'repo': 'https://github.com/coqui-ai/TTS', 'license': 'MPL-2.0', 'package': 'TTS', 'env': '', 'kind': 'py', 'desc': 'Text-to-speech synthesis toolkit.'},
    'baileys': {'num': 208, 'name': 'Baileys', 'repo': 'https://github.com/WhiskeySockets/Baileys', 'license': 'MIT', 'package': '', 'env': 'BAILEYS_GATEWAY_URL', 'kind': 'api', 'desc': 'WhatsApp Web JS library; use via local gateway bridge.'},
    'whatsapp_web': {'num': 209, 'name': 'whatsapp-web.js', 'repo': 'https://github.com/pedroslopez/whatsapp-web.js', 'license': 'Apache-2.0', 'package': '', 'env': 'WHATSAPP_WEB_GATEWAY_URL', 'kind': 'api', 'desc': 'WhatsApp Web JS client; local gateway bridge.'},
    'evolution_api': {'num': 210, 'name': 'Evolution API', 'repo': 'https://github.com/EvolutionAPI/evolution-api', 'license': 'Apache-2.0', 'package': '', 'env': 'EVOLUTION_API_URL', 'kind': 'api', 'desc': 'WhatsApp REST gateway (unofficial).'},
    'nodemailer': {'num': 211, 'name': 'Nodemailer', 'repo': 'https://github.com/nodemailer/nodemailer', 'license': 'MIT', 'package': '', 'env': 'NODEMAILER_GATEWAY_URL', 'kind': 'api', 'desc': 'Node.js SMTP sender; local bridge endpoint.'},
    'postal': {'num': 212, 'name': 'Postal', 'repo': 'https://github.com/postalserver/postal', 'license': 'MIT', 'package': '', 'env': 'POSTAL_BASE_URL', 'kind': 'api', 'desc': 'Self-hosted mail server admin API.'},
    'imapflow': {'num': 213, 'name': 'ImapFlow', 'repo': 'https://github.com/postalsys/imapflow', 'license': 'MIT', 'package': '', 'env': 'IMAPFLOW_GATEWAY_URL', 'kind': 'api', 'desc': 'Node IMAP client; gateway bridge.'},
    'ortools': {'num': 214, 'name': 'OR-Tools', 'repo': 'https://github.com/google/or-tools', 'license': 'Apache-2.0', 'package': 'ortools', 'env': '', 'kind': 'py', 'desc': 'CP-SAT and routing solvers.'},
    'pulp': {'num': 215, 'name': 'PuLP', 'repo': 'https://github.com/coin-or/pulp', 'license': 'MIT', 'package': 'PuLP', 'env': '', 'kind': 'py', 'desc': 'Linear programming modelling.'},
    'vroom': {'num': 216, 'name': 'VROOM', 'repo': 'https://github.com/VROOM-Project/vroom', 'license': 'BSD-2-Clause', 'package': '', 'env': 'VROOM_BASE_URL', 'kind': 'api', 'desc': 'Vehicle routing optimisation server.'},
    'osrm': {'num': 217, 'name': 'OSRM', 'repo': 'https://github.com/Project-OSRM/osrm-backend', 'license': 'BSD-2-Clause', 'package': '', 'env': 'OSRM_BASE_URL', 'kind': 'api', 'desc': 'Routing engine HTTP API.'},
    'graphhopper': {'num': 218, 'name': 'GraphHopper', 'repo': 'https://github.com/graphhopper/graphhopper', 'license': 'Apache-2.0', 'package': '', 'env': 'GRAPHHOPPER_BASE_URL', 'kind': 'api', 'desc': 'Routing and isochrones API.'},
    'valhalla': {'num': 219, 'name': 'Valhalla', 'repo': 'https://github.com/valhalla/valhalla', 'license': 'MIT', 'package': '', 'env': 'VALHALLA_BASE_URL', 'kind': 'api', 'desc': 'Multimodal routing engine API.'},
    'pyomo': {'num': 220, 'name': 'Pyomo', 'repo': 'https://github.com/Pyomo/pyomo', 'license': 'BSD-3-Clause', 'package': 'Pyomo', 'env': '', 'kind': 'py', 'desc': 'Algebraic optimisation modelling.'},
    'cvxpy': {'num': 221, 'name': 'CVXPY', 'repo': 'https://github.com/cvxpy/cvxpy', 'license': 'Apache-2.0', 'package': 'cvxpy', 'env': '', 'kind': 'py', 'desc': 'Convex optimisation modelling.'},
    'pyvrp': {'num': 222, 'name': 'PyVRP', 'repo': 'https://github.com/PyVRP/PyVRP', 'license': 'MIT', 'package': 'PyVRP', 'env': '', 'kind': 'py', 'desc': 'VRP solver with hybrid genetic search.'},
    'timefold': {'num': 223, 'name': 'Timefold Solver', 'repo': 'https://github.com/TimefoldAI/timefold-solver', 'license': 'Apache-2.0', 'package': 'timefold-solver', 'env': '', 'kind': 'py', 'desc': 'Constraint solver (Python bindings).'},
    'dolibarr': {'num': 224, 'name': 'Dolibarr', 'repo': 'https://github.com/Dolibarr/dolibarr', 'license': 'GPL-3.0', 'package': '', 'env': 'DOLIBARR_BASE_URL', 'kind': 'api', 'desc': 'ERP/CRM REST API.'},
    'inventree': {'num': 225, 'name': 'InvenTree', 'repo': 'https://github.com/inventree/InvenTree', 'license': 'MIT', 'package': 'inventree', 'env': 'INVENTREE_BASE_URL', 'kind': 'py', 'desc': 'Inventory and parts management API client.'},
    'frepple': {'num': 226, 'name': 'frePPLe', 'repo': 'https://github.com/frePPLe/frepple', 'license': 'unverified', 'package': '', 'env': 'FREPPLE_BASE_URL', 'kind': 'api', 'desc': 'Production planning REST API (license verify karo).'},
    'openboxes': {'num': 227, 'name': 'OpenBoxes', 'repo': 'https://github.com/openboxes/openboxes', 'license': 'Apache-2.0', 'package': '', 'env': 'OPENBOXES_BASE_URL', 'kind': 'api', 'desc': 'Supply-chain inventory ERP API.'},
    'fleetbase': {'num': 228, 'name': 'Fleetbase', 'repo': 'https://github.com/fleetbase/fleetbase', 'license': 'AGPL-3.0', 'package': '', 'env': 'FLEETBASE_BASE_URL', 'kind': 'api', 'desc': 'Logistics and fleet operations API.'},
    'traccar': {'num': 229, 'name': 'Traccar', 'repo': 'https://github.com/traccar/traccar', 'license': 'Apache-2.0', 'package': '', 'env': 'TRACCAR_BASE_URL', 'kind': 'api', 'desc': 'GPS tracking server REST API.'},
    'prowler': {'num': 230, 'name': 'Prowler', 'repo': 'https://github.com/prowler-cloud/prowler', 'license': 'Apache-2.0', 'package': 'prowler', 'env': '', 'kind': 'py', 'desc': 'Cloud security assessment CLI/SDK.'},
    'trivy': {'num': 231, 'name': 'Trivy', 'repo': 'https://github.com/aquasecurity/trivy', 'license': 'Apache-2.0', 'package': '', 'env': 'TRIVY_BIN', 'kind': 'api', 'desc': 'Vulnerability scanner via CLI JSON output.'},
    'falco': {'num': 232, 'name': 'Falco', 'repo': 'https://github.com/falcosecurity/falco', 'license': 'Apache-2.0', 'package': '', 'env': 'FALCO_URL', 'kind': 'api', 'desc': 'Runtime security events bridge.'},
    'wazuh': {'num': 233, 'name': 'Wazuh', 'repo': 'https://github.com/wazuh/wazuh', 'license': 'GPL-2.0', 'package': '', 'env': 'WAZUH_BASE_URL', 'kind': 'api', 'desc': 'SIEM/XDR REST API.'},
    'openscap': {'num': 234, 'name': 'OpenSCAP', 'repo': 'https://github.com/OpenSCAP/openscap', 'license': 'LGPL-2.1', 'package': '', 'env': 'OPENSCAP_BIN', 'kind': 'api', 'desc': 'Compliance scanning via oscap binary.'},
    'complianceascode': {'num': 235, 'name': 'ComplianceAsCode', 'repo': 'https://github.com/ComplianceAsCode/content', 'license': 'unverified', 'package': '', 'env': 'COMPLIANCE_SSG_PATH', 'kind': 'api', 'desc': 'SCAP security guide content (data only).'},
    'opensanctions': {'num': 236, 'name': 'OpenSanctions', 'repo': 'https://github.com/opensanctions/opensanctions', 'license': 'MIT', 'package': 'opensanctions', 'env': '', 'kind': 'py', 'desc': 'Sanctions and PEP data toolkit.'},
    'yente': {'num': 237, 'name': 'Yente', 'repo': 'https://github.com/opensanctions/yente', 'license': 'MIT', 'package': '', 'env': 'YENTE_BASE_URL', 'kind': 'api', 'desc': 'Sanctions screening search API.'},
    'great_expectations': {'num': 238, 'name': 'Great Expectations', 'repo': 'https://github.com/great-expectations/great_expectations', 'license': 'Apache-2.0', 'package': 'great_expectations', 'env': '', 'kind': 'py', 'desc': 'Data quality expectations and validation.'},
    'openlineage': {'num': 239, 'name': 'OpenLineage', 'repo': 'https://github.com/OpenLineage/OpenLineage', 'license': 'Apache-2.0', 'package': 'openlineage-python', 'env': 'OPENLINEAGE_URL', 'kind': 'py', 'desc': 'Data lineage event client.'},
    'datahub': {'num': 240, 'name': 'DataHub', 'repo': 'https://github.com/datahub-project/datahub', 'license': 'Apache-2.0', 'package': 'acryl-datahub', 'env': '', 'kind': 'py', 'desc': 'Metadata platform client and emitter.'},
    'openmetadata': {'num': 241, 'name': 'OpenMetadata', 'repo': 'https://github.com/open-metadata/OpenMetadata', 'license': 'Apache-2.0', 'package': 'openmetadata-ingestion', 'env': 'OPENMETADATA_HOST', 'kind': 'py', 'desc': 'Metadata ingestion and catalog client.'},
    'spacy': {'num': 242, 'name': 'spaCy', 'repo': 'https://github.com/explosion/spaCy', 'license': 'MIT', 'package': 'spacy', 'env': '', 'kind': 'py', 'desc': 'Industrial NLP pipelines.'},
    'hapi_fhir': {'num': 243, 'name': 'HAPI FHIR', 'repo': 'https://github.com/hapifhir/hapi-fhir', 'license': 'Apache-2.0', 'package': '', 'env': 'HAPI_FHIR_BASE_URL', 'kind': 'api', 'desc': 'FHIR server REST operations.'},
    'medplum': {'num': 244, 'name': 'Medplum', 'repo': 'https://github.com/medplum/medplum', 'license': 'Apache-2.0', 'package': '', 'env': 'MEDPLUM_BASE_URL', 'kind': 'api', 'desc': 'FHIR backend REST API.'},
    'openmrs': {'num': 245, 'name': 'OpenMRS', 'repo': 'https://github.com/openmrs/openmrs-core', 'license': 'MPL-2.0', 'package': '', 'env': 'OPENMRS_BASE_URL', 'kind': 'api', 'desc': 'Medical records REST API.'},
    'monai': {'num': 246, 'name': 'MONAI', 'repo': 'https://github.com/Project-MONAI/MONAI', 'license': 'Apache-2.0', 'package': 'monai', 'env': '', 'kind': 'py', 'desc': 'Medical imaging deep learning toolkit.'},
    'ohif': {'num': 247, 'name': 'OHIF Viewers', 'repo': 'https://github.com/OHIF/Viewers', 'license': 'MIT', 'package': '', 'env': 'OHIF_BASE_URL', 'kind': 'api', 'desc': 'DICOM web viewer (web app).'},
    'spark_nlp': {'num': 248, 'name': 'Spark NLP', 'repo': 'https://github.com/JohnSnowLabs/spark-nlp', 'license': 'Apache-2.0', 'package': 'spark-nlp', 'env': '', 'kind': 'py', 'desc': 'NLP pipelines on Spark.'},
    'scispacy': {'num': 249, 'name': 'scispaCy', 'repo': 'https://github.com/allenai/scispacy', 'license': 'Apache-2.0', 'package': 'scispacy', 'env': '', 'kind': 'py', 'desc': 'Biomedical NLP models for spaCy.'},
    'ehrbase': {'num': 250, 'name': 'EHRbase', 'repo': 'https://github.com/ehrbase/ehrbase', 'license': 'Apache-2.0', 'package': '', 'env': 'EHRBASE_BASE_URL', 'kind': 'api', 'desc': 'openEHR clinical data REST API.'},
    'mimic_code': {'num': 251, 'name': 'MIMIC Code', 'repo': 'https://github.com/MIT-LCP/mimic-code', 'license': 'MIT', 'package': '', 'env': 'MIMIC_DATA_DIR', 'kind': 'api', 'desc': 'MIMIC concepts SQL (data only).'},
    'biopython': {'num': 252, 'name': 'Biopython', 'repo': 'https://github.com/biopython/biopython', 'license': 'BSD-3-Clause', 'package': 'biopython', 'env': '', 'kind': 'py', 'desc': 'Sequence and structure bioinformatics toolkit.'},
    'alphafold': {'num': 253, 'name': 'AlphaFold', 'repo': 'https://github.com/google-deepmind/alphafold', 'license': 'Apache-2.0', 'package': '', 'env': 'ALPHAFOLD_DIR', 'kind': 'api', 'desc': 'Structure prediction pipeline (heavy, GPU/DB).'},
    'rdkit': {'num': 254, 'name': 'RDKit', 'repo': 'https://github.com/rdkit/rdkit', 'license': 'BSD-3-Clause', 'package': 'rdkit', 'env': '', 'kind': 'py', 'desc': 'Cheminformatics toolkit.'},
    'deepchem': {'num': 255, 'name': 'DeepChem', 'repo': 'https://github.com/deepchem/deepchem', 'license': 'MIT', 'package': 'deepchem', 'env': '', 'kind': 'py', 'desc': 'Molecular machine learning.'},
    'chemprop': {'num': 256, 'name': 'Chemprop', 'repo': 'https://github.com/chemprop/chemprop', 'license': 'MIT', 'package': 'chemprop', 'env': '', 'kind': 'py', 'desc': 'Message-passing molecular property prediction.'},
    'opentrons': {'num': 257, 'name': 'Opentrons', 'repo': 'https://github.com/Opentrons/opentrons', 'license': 'Apache-2.0', 'package': 'opentrons', 'env': '', 'kind': 'py', 'desc': 'Lab robot protocol control API.'},
    'snakemake': {'num': 258, 'name': 'Snakemake', 'repo': 'https://github.com/snakemake/snakemake', 'license': 'MIT', 'package': 'snakemake', 'env': '', 'kind': 'py', 'desc': 'Workflow management engine.'},
    'nextflow': {'num': 259, 'name': 'Nextflow', 'repo': 'https://github.com/nextflow-io/nextflow', 'license': 'Apache-2.0', 'package': '', 'env': 'NEXTFLOW_BIN', 'kind': 'api', 'desc': 'JVM workflow engine via CLI.'},
    'pymatgen': {'num': 260, 'name': 'pymatgen', 'repo': 'https://github.com/materialsproject/pymatgen', 'license': 'MIT', 'package': 'pymatgen', 'env': '', 'kind': 'py', 'desc': 'Materials science analysis toolkit.'},
    'atomate2': {'num': 261, 'name': 'atomate2', 'repo': 'https://github.com/materialsproject/atomate2', 'license': 'BSD-3-Clause', 'package': 'atomate2', 'env': '', 'kind': 'py', 'desc': 'Materials workflows on jobflow.'},
    'ai_scientist': {'num': 262, 'name': 'AI Scientist', 'repo': 'https://github.com/SakanaAI/AI-Scientist', 'license': 'Apache-2.0', 'package': '', 'env': 'AI_SCIENTIST_DIR', 'kind': 'api', 'desc': 'Automated research pipeline (heavy).'},
    'aiida': {'num': 263, 'name': 'AiiDA', 'repo': 'https://github.com/aiidateam/aiida-core', 'license': 'MIT', 'package': 'aiida-core', 'env': '', 'kind': 'py', 'desc': 'Provenance-tracked workflow engine.'},
    'esm': {'num': 264, 'name': 'ESM', 'repo': 'https://github.com/facebookresearch/esm', 'license': 'MIT', 'package': 'fair-esm', 'env': '', 'kind': 'py', 'desc': 'Protein language models.'},
    'colabfold': {'num': 265, 'name': 'ColabFold', 'repo': 'https://github.com/sokrypton/ColabFold', 'license': 'unverified', 'package': 'colabfold', 'env': '', 'kind': 'py', 'desc': 'Fast AlphaFold2/ColabFold inference (license verify).'},
    'rfdiffusion': {'num': 266, 'name': 'RFdiffusion', 'repo': 'https://github.com/RosettaCommons/RFdiffusion', 'license': 'unverified', 'package': '', 'env': 'RFDIFFUSION_DIR', 'kind': 'api', 'desc': 'Protein diffusion design pipeline (GPU).'},
    'boltz': {'num': 267, 'name': 'Boltz', 'repo': 'https://github.com/jwohlwend/boltz', 'license': 'MIT', 'package': 'boltz', 'env': '', 'kind': 'py', 'desc': 'Biomolecular structure prediction.'},
    'ifcopenshell': {'num': 268, 'name': 'IfcOpenShell', 'repo': 'https://github.com/IfcOpenShell/IfcOpenShell', 'license': 'LGPL-3.0', 'package': 'ifcopenshell', 'env': '', 'kind': 'py', 'desc': 'IFC/BIM geometry and data toolkit.'},
    'thatopen': {'num': 269, 'name': 'That Open Engine', 'repo': 'https://github.com/ThatOpen/engine_components', 'license': 'MIT', 'package': '', 'env': 'THATOPEN_GATEWAY_URL', 'kind': 'api', 'desc': 'Web BIM components (JS).'},
    'freecad': {'num': 270, 'name': 'FreeCAD', 'repo': 'https://github.com/FreeCAD/FreeCAD', 'license': 'LGPL-2.1', 'package': '', 'env': 'FREECAD_BIN', 'kind': 'api', 'desc': 'Parametric CAD via CLI/python console.'},
    'speckle': {'num': 271, 'name': 'Speckle', 'repo': 'https://github.com/specklesystems/speckle-server', 'license': 'Apache-2.0', 'package': 'specklepy', 'env': 'SPECKLE_SERVER_URL', 'kind': 'py', 'desc': 'AEC data platform client.'},
    'openproject': {'num': 272, 'name': 'OpenProject', 'repo': 'https://github.com/opf/openproject', 'license': 'GPL-3.0', 'package': '', 'env': 'OPENPROJECT_BASE_URL', 'kind': 'api', 'desc': 'Project management API.'},
    'leantime': {'num': 273, 'name': 'Leantime', 'repo': 'https://github.com/Leantime/leantime', 'license': 'AGPL-3.0', 'package': '', 'env': 'LEANTIME_BASE_URL', 'kind': 'api', 'desc': 'Project management API.'},
    'plane': {'num': 274, 'name': 'Plane', 'repo': 'https://github.com/makeplane/plane', 'license': 'AGPL-3.0', 'package': '', 'env': 'PLANE_BASE_URL', 'kind': 'api', 'desc': 'Project tracking API.'},
    'frappe_hrms': {'num': 275, 'name': 'Frappe HRMS', 'repo': 'https://github.com/frappe/hrms', 'license': 'GPL-3.0', 'package': '', 'env': 'FRAPPE_HRMS_URL', 'kind': 'api', 'desc': 'HR and payroll API.'},
    'ros2': {'num': 276, 'name': 'ROS 2', 'repo': 'https://github.com/ros2/ros2', 'license': 'Apache-2.0', 'package': '', 'env': 'ROS_DISTRO', 'kind': 'api', 'desc': 'ROS 2 middleware (rclpy when sourced).'},
    'moveit2': {'num': 277, 'name': 'MoveIt 2', 'repo': 'https://github.com/moveit/moveit2', 'license': 'BSD-3-Clause', 'package': '', 'env': 'ROS_DISTRO', 'kind': 'api', 'desc': 'Motion planning stack for ROS 2.'},
    'gazebo': {'num': 278, 'name': 'Gazebo', 'repo': 'https://github.com/gazebosim/gz-sim', 'license': 'Apache-2.0', 'package': '', 'env': 'GZ_SIM_BIN', 'kind': 'api', 'desc': 'Robot simulation CLI.'},
    'gymnasium': {'num': 279, 'name': 'Gymnasium', 'repo': 'https://github.com/Farama-Foundation/Gymnasium', 'license': 'MIT', 'package': 'gymnasium', 'env': '', 'kind': 'py', 'desc': 'Reinforcement learning environments API.'},
    'mujoco': {'num': 280, 'name': 'MuJoCo', 'repo': 'https://github.com/google-deepmind/mujoco', 'license': 'Apache-2.0', 'package': 'mujoco', 'env': '', 'kind': 'py', 'desc': 'Physics simulation engine.'},
    'isaaclab': {'num': 281, 'name': 'Isaac Lab', 'repo': 'https://github.com/isaac-sim/IsaacLab', 'license': 'BSD-3-Clause', 'package': '', 'env': 'ISAACLAB_DIR', 'kind': 'api', 'desc': 'GPU robot learning on Isaac Sim.'},
    'lerobot': {'num': 282, 'name': 'LeRobot', 'repo': 'https://github.com/huggingface/lerobot', 'license': 'Apache-2.0', 'package': 'lerobot', 'env': '', 'kind': 'py', 'desc': 'Robot learning datasets and policies.'},
    'openvla': {'num': 283, 'name': 'OpenVLA', 'repo': 'https://github.com/openvla/openvla', 'license': 'unverified', 'package': '', 'env': 'OPENVLA_DIR', 'kind': 'api', 'desc': 'Vision-language-action model (GPU).'},
    'openpi': {'num': 284, 'name': 'openpi', 'repo': 'https://github.com/Physical-Intelligence/openpi', 'license': 'Apache-2.0', 'package': '', 'env': 'OPENPI_DIR', 'kind': 'api', 'desc': 'Robot policy models (GPU).'},
    'habitat_lab': {'num': 285, 'name': 'Habitat Lab', 'repo': 'https://github.com/facebookresearch/habitat-lab', 'license': 'MIT', 'package': '', 'env': 'HABITAT_DIR', 'kind': 'api', 'desc': 'Embodied AI simulator.'},
    'rlbench': {'num': 286, 'name': 'RLBench', 'repo': 'https://github.com/stepjam/RLBench', 'license': 'unverified', 'package': '', 'env': 'RLBENCH_DIR', 'kind': 'api', 'desc': 'Robot manipulation benchmark.'},
    'bullet': {'num': 287, 'name': 'Bullet', 'repo': 'https://github.com/bulletphysics/bullet3', 'license': 'Zlib', 'package': 'pybullet', 'env': '', 'kind': 'py', 'desc': 'Physics simulation via pybullet.'},
    'genesis': {'num': 288, 'name': 'Genesis', 'repo': 'https://github.com/Genesis-Embodied-AI/Genesis', 'license': 'Apache-2.0', 'package': 'genesis-world', 'env': '', 'kind': 'py', 'desc': 'Generative physics engine.'},
    'navigation2': {'num': 289, 'name': 'Navigation2', 'repo': 'https://github.com/ros-navigation/navigation2', 'license': 'Apache-2.0', 'package': '', 'env': 'ROS_DISTRO', 'kind': 'api', 'desc': 'ROS 2 navigation stack.'},
    'drake': {'num': 290, 'name': 'Drake', 'repo': 'https://github.com/RobotLocomotion/drake', 'license': 'BSD-3-Clause', 'package': 'drake', 'env': '', 'kind': 'py', 'desc': 'Model-based robotics toolbox.'},
    'legged_gym': {'num': 291, 'name': 'Legged Gym', 'repo': 'https://github.com/leggedrobotics/legged_gym', 'license': 'BSD-3-Clause', 'package': '', 'env': 'LEGGED_GYM_DIR', 'kind': 'api', 'desc': 'Legged robot RL training (Isaac Gym).'},
    'diffusion_policy': {'num': 292, 'name': 'Diffusion Policy', 'repo': 'https://github.com/real-stanford/diffusion_policy', 'license': 'MIT', 'package': '', 'env': 'DIFFUSION_POLICY_DIR', 'kind': 'api', 'desc': 'Visuomotor diffusion policies.'},
    'robosuite': {'num': 293, 'name': 'robosuite', 'repo': 'https://github.com/ARISE-Initiative/robosuite', 'license': 'MIT', 'package': 'robosuite', 'env': '', 'kind': 'py', 'desc': 'Robot manipulation simulation.'},
    'ml_agents': {'num': 294, 'name': 'ML-Agents', 'repo': 'https://github.com/Unity-Technologies/ml-agents', 'license': 'Apache-2.0', 'package': 'mlagents', 'env': '', 'kind': 'py', 'desc': 'Unity reinforcement learning toolkit.'},
    'gtsam': {'num': 295, 'name': 'GTSAM', 'repo': 'https://github.com/borglab/gtsam', 'license': 'BSD-3-Clause', 'package': 'gtsam', 'env': '', 'kind': 'py', 'desc': 'Factor-graph SLAM library.'},
    'px4': {'num': 296, 'name': 'PX4', 'repo': 'https://github.com/PX4/PX4-Autopilot', 'license': 'BSD-3-Clause', 'package': '', 'env': 'PX4_DIR', 'kind': 'api', 'desc': 'Autopilot firmware; SITL/MAVLink bridge.'},
    'ardupilot': {'num': 297, 'name': 'ArduPilot', 'repo': 'https://github.com/ArduPilot/ardupilot', 'license': 'GPL-3.0', 'package': 'pymavlink', 'env': 'ARDUPILOT_DIR', 'kind': 'py', 'desc': 'Autopilot MAVLink control.'},
    'autoware': {'num': 298, 'name': 'Autoware', 'repo': 'https://github.com/autowarefoundation/autoware', 'license': 'Apache-2.0', 'package': '', 'env': 'AUTOWARE_DIR', 'kind': 'api', 'desc': 'Autonomous driving stack (ROS 2).'},
    'openpilot': {'num': 299, 'name': 'openpilot', 'repo': 'https://github.com/commaai/openpilot', 'license': 'MIT', 'package': '', 'env': 'OPENPILOT_DIR', 'kind': 'api', 'desc': 'ADAS stack (hardware specific).'},
    'carla': {'num': 300, 'name': 'CARLA', 'repo': 'https://github.com/carla-simulator/carla', 'license': 'MIT', 'package': 'carla', 'env': 'CARLA_HOST', 'kind': 'py', 'desc': 'Autonomous driving simulator client.'},
}


def _module(slug: str):
    return importlib.import_module("brain." + slug + "_integration")


def available(slug: str) -> bool:
    """Return True when the bridge reports itself usable."""
    meta = REGISTRY.get(slug)
    if not meta:
        return False
    try:
        return bool(getattr(_module(slug), "is_" + slug + "_available")())
    except Exception:
        return False


def info(slug: str) -> dict:
    """Return the integration info dict (never raises)."""
    try:
        return _module(slug).__dict__["%s_get_info" % slug]()
    except Exception as exc:
        meta = REGISTRY.get(slug, {})
        return {"name": meta.get("name", slug), "available": False,
                "error": "%s: %s" % (type(exc).__name__, exc)}


def dispatch(slug, op="info", text="", query="", namespace="", k=3, **extra):
    """op: info | add | search — sab integrations ke liye ek hi entry point."""
    meta = REGISTRY.get(slug)
    if not meta:
        return {"ok": False, "error": "unknown repo slug: %s" % slug}
    op = str(op or "info").strip().lower()
    try:
        mod = _module(slug)
    except Exception as exc:
        return {"ok": False, "slug": slug,
                "error": "%s: %s" % (type(exc).__name__, exc)}
    try:
        if op in ("info", "get_info", "check", "status", "help"):
            return dict(getattr(mod, "%s_get_info" % slug)())
        if op in ("add", "add_memory", "memory_add", "remember"):
            add = getattr(mod, "%s_memory_add" % slug)
            return {"ok": True, "result": add(text, namespace) if namespace else add(text)}
        if op in ("search", "search_memory", "memory_search", "recall"):
            search = getattr(mod, "%s_memory_search" % slug)
            return {"ok": True, "results": search(query, namespace or slug, int(k))}
        return {"ok": False, "error": "op: info | add | search"}
    except Exception as exc:
        return {"ok": False, "slug": slug, "op": op,
                "error": "%s: %s" % (type(exc).__name__, exc)}


def stack_summary() -> dict:
    """Counts by domain kind, for status reporting."""
    py = sum(1 for m in REGISTRY.values() if m["kind"] == "py")
    api = len(REGISTRY) - py
    ready = [s for s in REGISTRY if available(s)]
    return {"total": len(REGISTRY), "python_packages": py,
            "service_adapters": api, "ready_now": len(ready),
            "ready": sorted(ready)}


def wave_repo_tools() -> dict:
    """Build TOOLS entries (one per repo) without importing any module."""
    tools = {}
    for slug, meta in REGISTRY.items():
        tools[slug] = {
            "func": _make_tool(slug),
            "desc": ("%s (%s) bridge #%s: optional package/adapter + OKTIMAS memory. "
                     "op: info | add | search." % (meta["name"], meta["license"], meta["num"])),
            "params": ["op", "text", "query", "namespace", "k"],
        }
    return tools


def _make_tool(slug):
    def _tool(op="info", text="", query="", namespace="", k=3, **extra):
        return dispatch(slug, op=op, text=text, query=query,
                        namespace=namespace, k=k, **extra)
    _tool.__name__ = "tool_wave_" + slug
    return _tool
