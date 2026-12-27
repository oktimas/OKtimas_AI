"""222-repo BATCH ENGINE — processes the master triage list automatically.

Strategy (honest & fast):
- Group repos by CATEGORY (language/ecosystem) — one adapter module per group
  beats 222 tiny wrappers (reuse, no duplicate code).
- Each repo gets: category → safety-flag → decide (install/house-pattern/
  defer) → mark in triage → registry entry.
- Pip-installable repos: install to D: cache (queued, batched).
- TS/JS/UI/heavy repos: house-pattern skill modules (offline-safe).
- Already-integrated 18: marked done (dedupe).

Usage:
  python tools/batch222_engine.py --plan      # show plan (dry run)
  python tools/batch222_engine.py --run 6A    # run one wave fully
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TRIAGE = ROOT / "docs" / "MASTER_222_TRIAGE.md"
STATE = ROOT / "data" / "batch222_state.json"
PIP_CACHE = r"D:\oktimas_workspace\pip-cache"

# Wave-6A coding-agent cluster — full definitions (grouped integration)
WAVES = {
    "6A": [
        # (name, github, style, pip_pkg_or_None, module_name)
        ("smolagents", "huggingface/smolagents", "pip", "smolagents", "brain/smolagents_layer.py"),
        ("aider", "Aider-AI/aider", "pip", "aider-chat", "tools/aider_bridge.py"),
        ("continue", "continuedev/continue", "house", None, "tools/continue_context.py"),
        ("cline", "cline/cline", "house", None, "tools/cline_bridge.py"),
        ("claude-code", "anthropics/claude-code", "house", None, "tools/claude_code_bridge.py"),
        ("openhands", "All-Hands-AI/OpenHands", "pip-optional", "openhands-ai", "tools/openhands_bridge.py"),
        ("swe-agent", "SWE-agent/SWE-agent", "pip-optional", None, "tools/swe_agent_bridge.py"),
        ("OpenHands-lite", "All-Hands-AI/OpenHands", "dedupe", None, "tools/openhands_bridge.py"),
    ],
    "6B": [
        ("react", "facebook/react", "house", None, "tools/web_dev_kit.py"),
        ("next.js", "vercel/next.js", "house", None, "tools/web_dev_kit.py"),
        ("vue-core", "vuejs/core", "house", None, "tools/web_dev_kit.py"),
        ("svelte", "sveltejs/svelte", "house", None, "tools/web_dev_kit.py"),
        ("tailwindcss", "tailwindlabs/tailwindcss", "house", None, "tools/web_dev_kit.py"),
        ("shadcn-ui", "shadcn-ui/ui", "house", None, "tools/web_dev_kit.py"),
        ("express", "expressjs/express", "house", None, "tools/backend_kit.py"),
        ("nest", "nestjs/nest", "house", None, "tools/backend_kit.py"),
        ("django", "django/django", "dedupe", None, "tools/backend_kit.py"),
        ("fastapi", "fastapi/fastapi", "dedupe", None, "tools/backend_kit.py"),
        ("laravel", "laravel/laravel", "house", None, "tools/backend_kit.py"),
        ("developer-roadmap", "kamranahmedse/developer-roadmap", "ref", None, "tools/learn_kit.py"),
    ],
    "6C": [
        ("freeCodeCamp", "freeCodeCamp/freeCodeCamp", "house", None, "tools/learn_kit.py"),
        ("50projects50days", "bradtraversy/50projects50days", "house", None, "tools/learn_kit.py"),
        ("system-design-primer", "donnemartin/system-design-primer", "ref", None, "tools/learn_kit.py"),
        ("java-design-patterns", "iluwatar/java-design-patterns", "ref", None, "tools/learn_kit.py"),
        ("python-patterns", "faif/python-patterns", "ref", None, "tools/learn_kit.py"),
        ("coding-interview-university", "jwasham/coding-interview-university", "ref", None, "tools/learn_kit.py"),
        ("free-programming-books", "EbookFoundation/free-programming-books", "ref", None, "tools/learn_kit.py"),
    ],
    "6D": [
        ("flutter", "flutter/flutter", "house", None, "tools/mobile_kit.py"),
        ("react-native", "facebook/react-native", "house", None, "tools/mobile_kit.py"),
        ("expo", "expo/expo", "house", None, "tools/mobile_kit.py"),
        ("compose-samples", "android/compose-samples", "ref", None, "tools/mobile_kit.py"),
        ("compose-multiplatform", "JetBrains/compose-multiplatform", "ref", None, "tools/mobile_kit.py"),
        ("fastlane", "fastlane/fastlane", "pip-optional", "fastlane", "tools/mobile_kit.py"),
    ],
    "6E": [
        ("cpython", "python/cpython", "ref", None, "tools/lang_kit.py"),
        ("go", "golang/go", "ref", None, "tools/lang_kit.py"),
        ("rust", "rust-lang/rust", "ref", None, "tools/lang_kit.py"),
        ("rustlings", "rust-lang/rustlings", "house", None, "tools/lang_kit.py"),
        ("learn-go-with-tests", "quii/learn-go-with-tests", "ref", None, "tools/lang_kit.py"),
        ("CppCoreGuidelines", "isocpp/CppCoreGuidelines", "ref", None, "tools/lang_kit.py"),
        ("algorithms-python", "TheAlgorithms/Python", "pip", "thealgorithms", "tools/lang_kit.py"),
        ("awesome-python", "vinta/awesome-python", "ref", None, "tools/lang_kit.py"),
        ("awesome-go", "avelino/awesome-go", "ref", None, "tools/lang_kit.py"),
        ("awesome-rust", "rust-unofficial/awesome-rust", "ref", None, "tools/lang_kit.py"),
    ],
    "6F": [
        ("WordPress", "WordPress/WordPress", "ref", None, "tools/ecom_kit.py"),
        ("gutenberg", "WordPress/gutenberg", "ref", None, "tools/ecom_kit.py"),
        ("WooCommerce", "woocommerce/woocommerce", "ref", None, "tools/ecom_kit.py"),
        ("WP-standards", "WordPress/wpcs", "ref", None, "tools/ecom_kit.py"),
        ("sage", "roots/sage", "ref", None, "tools/ecom_kit.py"),
        ("shopify-dawn", "Shopify/dawn", "ref", None, "tools/ecom_kit.py"),
        ("shopify-cli", "Shopify/cli", "ref", None, "tools/ecom_kit.py"),
        ("shopify-hydrogen", "Shopify/hydrogen", "ref", None, "tools/ecom_kit.py"),
        ("shopify-theme-tools", "Shopify/theme-tools", "pip-optional", "@shopify/cli", "tools/ecom_kit.py"),
    ],
    "6G": [
        ("godot", "godotengine/godot", "house", None, "tools/game_kit.py"),
        ("UnityCsReference", "Unity-Technologies/UnityCsReference", "ref", None, "tools/game_kit.py"),
        ("ecs-samples", "Unity-Technologies/EntityComponentSystemSamples", "ref", None, "tools/game_kit.py"),
        ("ml-agents", "Unity-Technologies/ml-agents", "pip-optional", "mlagents", "tools/game_kit.py"),
        ("UnrealEngine", "EpicGames/UnrealEngine", "heavy-defer", None, "tools/game_kit.py"),
        ("ActionRoguelike", "tomlooman/ActionRoguelike", "ref", None, "tools/game_kit.py"),
        ("Mirror", "MirrorNetworking/Mirror", "ref", None, "tools/game_kit.py"),
        ("bevy", "bevyengine/bevy", "ref", None, "tools/game_kit.py"),
        ("libgdx", "libgdx/libgdx", "ref", None, "tools/game_kit.py"),
        ("awesome-unity", "justinwasdin/awesome-unity", "ref", None, "tools/game_kit.py"),
        ("magictools", "ellisonleao/magictools", "ref", None, "tools/game_kit.py"),
    ],
    "6H": [
        ("solidity", "ethereum/solidity", "ref", None, "tools/web3_kit.py"),
        ("foundry", "foundry-rs/foundry", "heavy-defer", None, "tools/web3_kit.py"),
        ("hardhat", "NomicFoundation/hardhat", "house", None, "tools/web3_kit.py"),
        ("OpenZeppelin", "OpenZeppelin/openzeppelin-contracts", "ref", None, "tools/web3_kit.py"),
        ("slither", "crytic/slither", "pip", "slither-analyzer", "tools/web3_kit.py"),
        ("echidna", "crytic/echidna", "heavy-defer", None, "tools/web3_kit.py"),
        ("building-secure-contracts", "crytic/building-secure-contracts", "ref", None, "tools/web3_kit.py"),
        ("solidity-best-practices", "ConsenSys/smart-contract-best-practices", "ref", None, "tools/web3_kit.py"),
        ("ethers.js", "ethers-io/ethers.js", "pip-optional", "ethers", "tools/web3_kit.py"),
        ("viem", "wevm/viem", "pip-optional", "viem", "tools/web3_kit.py"),
        ("scaffold-eth-2", "scaffold-eth/scaffold-eth-2", "ref", None, "tools/web3_kit.py"),
        ("uniswap-v3-core", "Uniswap/v3-core", "ref", None, "tools/web3_kit.py"),
        ("solmate", "transmissions11/solmate", "ref", None, "tools/web3_kit.py"),
        ("solady", "Vectorized/solady", "ref", None, "tools/web3_kit.py"),
        ("chainlink", "smartcontractkit/chainlink", "heavy-defer", None, "tools/web3_kit.py"),
        ("anchor", "coral-xyz/anchor", "heavy-defer", None, "tools/web3_kit.py"),
        ("DeFiHackLabs", "SunWeb3Sec/DeFiHackLabs", "ref", None, "tools/web3_kit.py"),
        ("foundry-course", "Cyfrin/foundry-full-course-f23", "ref", None, "tools/web3_kit.py"),
    ],
    "6I": [
        ("moby", "moby/moby", "ref", None, "tools/devops_kit.py"),
        ("kubernetes", "kubernetes/kubernetes", "ref", None, "tools/devops_kit.py"),
        ("helm", "helm/helm", "pip-optional", "helm", "tools/devops_kit.py"),
        ("terraform", "hashicorp/terraform", "ref", None, "tools/devops_kit.py"),
        ("ansible", "ansible/ansible", "pip-optional", "ansible", "tools/devops_kit.py"),
        ("argo-cd", "argoproj/argo-cd", "heavy-defer", None, "tools/devops_kit.py"),
        ("jenkins", "jenkinsci/jenkins", "ref", None, "tools/devops_kit.py"),
        ("starter-workflows", "actions/starter-workflows", "ref", None, "tools/devops_kit.py"),
        ("prometheus", "prometheus/prometheus", "ref", None, "tools/devops_kit.py"),
        ("grafana", "grafana/grafana", "heavy-defer", None, "tools/devops_kit.py"),
        ("otel-collector", "open-telemetry/opentelemetry-collector", "ref", None, "tools/devops_kit.py"),
        ("trivy", "aquasecurity/trivy", "heavy-defer", None, "tools/devops_kit.py"),
        ("aws-cli", "aws/aws-cli", "pip", "awscli", "tools/devops_kit.py"),
        ("aws-cdk", "aws/aws-cdk", "pip-optional", "aws-cdk", "tools/devops_kit.py"),
        ("azure-cli", "Azure/azure-cli", "pip-optional", "azure-cli", "tools/devops_kit.py"),
        ("microservices-demo", "GoogleCloudPlatform/microservices-demo", "ref", None, "tools/devops_kit.py"),
        ("devops-exercises", "bregman-arie/devops-exercises", "ref", None, "tools/devops_kit.py"),
        ("90DaysOfDevOps", "MichaelCade/90DaysOfDevOps", "ref", None, "tools/devops_kit.py"),
        ("k8s-hard-way", "kelseyhightower/kubernetes-the-hard-way", "ref", None, "tools/devops_kit.py"),
    ],
    "6J": [
        ("OpenAPI-spec", "OAI/OpenAPI-Specification", "ref", None, "tools/api_kit.py"),
        ("swagger-ui", "swagger-api/swagger-ui", "ref", None, "tools/api_kit.py"),
        ("graphql-js", "graphql/graphql-js", "pip-optional", "graphql-core", "tools/api_kit.py"),
        ("apollo-server", "apollographql/apollo-server", "house", None, "tools/api_kit.py"),
        ("hasura", "hasura/graphql-engine", "heavy-defer", None, "tools/api_kit.py"),
        ("grpc", "grpc/grpc", "pip", "grpcio", "tools/api_kit.py"),
        ("trpc", "trpc/trpc", "house", None, "tools/api_kit.py"),
        ("kong", "Kong/kong", "heavy-defer", None, "tools/api_kit.py"),
        ("celery", "celery/celery", "dedupe", None, "tools/api_kit.py"),
        ("n8n", "n8n-io/n8n", "heavy-defer", None, "tools/api_kit.py"),
        ("activepieces", "activepieces/activepieces", "heavy-defer", None, "tools/api_kit.py"),
        ("windmill", "windmill-labs/windmill", "heavy-defer", None, "tools/api_kit.py"),
        ("public-apis", "public-apis/public-apis", "ref", None, "tools/api_kit.py"),
        ("api-guidelines", "microsoft/api-guidelines", "ref", None, "tools/api_kit.py"),
    ],
    "6K": [
        ("botpress", "botpress/botpress", "house", None, "tools/ai_builder_kit.py"),
        ("Flowise", "FlowiseAI/Flowise", "heavy-defer", None, "tools/ai_builder_kit.py"),
        ("langflow", "langflow-ai/langflow", "pip-optional", "langflow", "tools/ai_builder_kit.py"),
        ("open-webui", "open-webui/open-webui", "heavy-defer", None, "tools/ai_builder_kit.py"),
        ("vllm", "vllm-project/vllm", "heavy-defer", None, "tools/ai_builder_kit.py"),
        ("mem0", "mem0ai/mem0", "pip", "mem0ai", "tools/ai_builder_kit.py"),
        ("pgvector", "pgvector/pgvector", "ref", None, "tools/db_kit.py"),
        ("RAG_Techniques", "NirDiamant/RAG_Techniques", "ref", None, "tools/ai_builder_kit.py"),
        ("GenAI_Agents", "NirDiamant/GenAI_Agents", "ref", None, "tools/ai_builder_kit.py"),
    ],
    "6L": [
        ("playwright", "microsoft/playwright", "pip", "playwright", "tools/testing_kit.py"),
        ("selenium", "SeleniumHQ/selenium", "dedupe", None, "tools/testing_kit.py"),
        ("cypress", "cypress-io/cypress", "house", None, "tools/testing_kit.py"),
        ("webdriverio", "webdriverio/webdriverio", "house", None, "tools/testing_kit.py"),
        ("appium", "appium/appium", "house", None, "tools/testing_kit.py"),
        ("jest", "jestjs/jest", "house", None, "tools/testing_kit.py"),
        ("vitest", "vitest-dev/vitest", "house", None, "tools/testing_kit.py"),
        ("pytest", "pytest-dev/pytest", "dedupe", None, "tools/testing_kit.py"),
        ("react-testing-library", "testing-library/react-testing-library", "house", None, "tools/testing_kit.py"),
        ("robotframework", "robotframework/robotframework", "pip", "robotframework", "tools/testing_kit.py"),
        ("k6", "grafana/k6", "heavy-defer", None, "tools/testing_kit.py"),
        ("jmeter", "apache/jmeter", "heavy-defer", None, "tools/testing_kit.py"),
        ("locust", "locustio/locust", "pip", "locust", "tools/testing_kit.py"),
        ("zaproxy", "zaproxy/zaproxy", "heavy-defer", None, "tools/testing_kit.py"),
        ("allure", "allure-framework/allure2", "ref", None, "tools/testing_kit.py"),
        ("js-testing-best-practices", "goldbergyoni/javascript-testing-best-practices", "ref", None, "tools/testing_kit.py"),
        ("sonarqube", "SonarSource/sonarqube", "heavy-defer", None, "tools/testing_kit.py"),
    ],
    "6M": [
        ("appsmith", "appsmithorg/appsmith", "heavy-defer", None, "tools/baas_kit.py"),
        ("ToolJet", "ToolJet/ToolJet", "heavy-defer", None, "tools/baas_kit.py"),
        ("budibase", "Budibase/budibase", "heavy-defer", None, "tools/baas_kit.py"),
        ("NocoDB", "nocodb/nocodb", "heavy-defer", None, "tools/baas_kit.py"),
        ("directus", "directus/directus", "heavy-defer", None, "tools/baas_kit.py"),
        ("strapi", "strapi/strapi", "heavy-defer", None, "tools/baas_kit.py"),
        ("supabase", "supabase/supabase", "ref", None, "tools/baas_kit.py"),
        ("pocketbase", "pocketbase/pocketbase", "ref", None, "tools/baas_kit.py"),
        ("GrapesJS", "GrapesJS/grapesjs", "house", None, "tools/baas_kit.py"),
        ("refine", "refinedev/refine", "house", None, "tools/baas_kit.py"),
    ],
    "6N": [
        ("postgres", "postgres/postgres", "ref", None, "tools/db_kit.py"),
        ("mysql", "mysql/mysql-server", "ref", None, "tools/db_kit.py"),
        ("mongo", "mongodb/mongo", "ref", None, "tools/db_kit.py"),
        ("redis", "redis/redis", "ref", None, "tools/db_kit.py"),
        ("ClickHouse", "ClickHouse/ClickHouse", "ref", None, "tools/db_kit.py"),
        ("cockroach", "cockroachdb/cockroach", "heavy-defer", None, "tools/db_kit.py"),
        ("timescaledb", "timescale/timescaledb", "ref", None, "tools/db_kit.py"),
        ("citus", "citusdata/citus", "ref", None, "tools/db_kit.py"),
        ("vitess", "vitessio/vitess", "heavy-defer", None, "tools/db_kit.py"),
        ("prisma", "prisma/prisma", "house", None, "tools/db_kit.py"),
        ("drizzle", "drizzle-team/drizzle-orm", "house", None, "tools/db_kit.py"),
        ("sqlalchemy", "sqlalchemy/sqlalchemy", "dedupe", None, "tools/db_kit.py"),
        ("flyway", "flyway/flyway", "heavy-defer", None, "tools/db_kit.py"),
        ("liquibase", "liquibase/liquibase", "heavy-defer", None, "tools/db_kit.py"),
        ("pgbouncer", "pgbouncer/pgbouncer", "ref", None, "tools/db_kit.py"),
        ("dbeaver", "dbeaver/dbeaver", "ref", None, "tools/db_kit.py"),
        ("pgadmin", "pgadmin-org/pgadmin4", "ref", None, "tools/db_kit.py"),
        ("pgcli", "dbcli/pgcli", "pip", "pgcli", "tools/db_kit.py"),
    ],
    "6O": [
        ("arduino", "arduino/Arduino", "ref", None, "tools/iot_kit.py"),
        ("esp-idf", "espressif/esp-idf", "ref", None, "tools/iot_kit.py"),
        ("arduino-esp32", "espressif/arduino-esp32", "ref", None, "tools/iot_kit.py"),
        ("micropython", "micropython/micropython", "ref", None, "tools/iot_kit.py"),
        ("circuitpython", "adafruit/circuitpython", "ref", None, "tools/iot_kit.py"),
        ("FreeRTOS", "FreeRTOS/FreeRTOS-Kernel", "ref", None, "tools/iot_kit.py"),
        ("zephyr", "zephyrproject-rtos/zephyr", "ref", None, "tools/iot_kit.py"),
        ("mbed-os", "ARMmbed/mbed-os", "ref", None, "tools/iot_kit.py"),
        ("RIOT", "RIOT-OS/RIOT", "ref", None, "tools/iot_kit.py"),
        ("pico-sdk", "raspberrypi/pico-sdk", "ref", None, "tools/iot_kit.py"),
        ("platformio", "platformio/platformio-core", "pip", "platformio", "tools/iot_kit.py"),
        ("mosquitto", "eclipse/mosquitto", "ref", None, "tools/iot_kit.py"),
        ("paho-mqtt", "eclipse/paho.mqtt.python", "pip", "paho-mqtt", "tools/iot_kit.py"),
        ("emqx", "emqx/emqx", "heavy-defer", None, "tools/iot_kit.py"),
        ("esphome", "esphome/esphome", "pip-optional", "esphome", "tools/iot_kit.py"),
        ("home-assistant", "home-assistant/core", "pip-optional", "homeassistant", "tools/iot_kit.py"),
        ("Tasmota", "arendst/Tasmota", "ref", None, "tools/iot_kit.py"),
        ("thingsboard", "thingsboard/thingsboard", "heavy-defer", None, "tools/iot_kit.py"),
        ("embassy", "embassy-rs/embassy", "ref", None, "tools/iot_kit.py"),
        ("tinygo", "tinygo-org/tinygo", "heavy-defer", None, "tools/iot_kit.py"),
        ("awesome-embedded-rust", "rust-embedded/awesome-embedded-rust", "ref", None, "tools/iot_kit.py"),
    ],
    # ---- WAVE-7: media/video/audio/tts/image master list (150 repos) ----
    "7A": [  # agents + workflow (1-15) — already-integrated = auto dedupe via state
        ("n8n-7", "n8n-io/n8n", "heavy-defer", None, "tools/api_kit.py"),
        ("dify", "langgenius/dify", "heavy-defer", None, "tools/ai_builder_kit.py"),
        ("awesome-ai-agents", "e2b-dev/awesome-ai-agents", "ref", None, "tools/ai_builder_kit.py"),
    ],
    "7B": [  # video editing / composition (16-42)
        ("moviepy", "Zulko/moviepy", "pip", "moviepy", "tools/media_video_kit.py"),
        ("remotion", "remotion-dev/remotion", "house", None, "tools/media_video_kit.py"),
        ("revideo", "redotvideo/revideo", "house", None, "tools/media_video_kit.py"),
        ("motion-canvas", "motion-canvas/motion-canvas", "house", None, "tools/media_video_kit.py"),
        ("manim", "ManimCommunity/manim", "pip-optional", "manim", "tools/media_video_kit.py"),
        ("editly", "mifi/editly", "house", None, "tools/media_video_kit.py"),
        ("lossless-cut", "mifi/lossless-cut", "house", None, "tools/media_video_kit.py"),
        ("auto-editor", "WyattBlue/auto-editor", "pip-optional", "auto-editor", "tools/media_video_kit.py"),
        ("jumpcutter", "carykh/jumpcutter", "house", None, "tools/media_video_kit.py"),
        ("unsilence", "lagmoellertim/unsilence", "house", None, "tools/media_video_kit.py"),
        ("pyscenedetect", "Breakthrough/PySceneDetect", "pip", "scenedetect", "tools/media_video_kit.py"),
        ("ffmpeg-wasm", "ffmpegwasm/ffmpeg.wasm", "house", None, "tools/media_video_kit.py"),
        ("shotcut", "mltframework/shotcut", "heavy-defer", None, "tools/media_video_kit.py"),
        ("openshot", "OpenShot/openshot-qt", "house", None, "tools/media_video_kit.py"),
        ("kdenlive", "KDE/kdenlive", "heavy-defer", None, "tools/media_video_kit.py"),
        ("olive", "olive-editor/olive", "heavy-defer", None, "tools/media_video_kit.py"),
        ("pydavinci", "pedrolabonia/pydavinci", "house", None, "tools/media_video_kit.py"),
        ("pyjianyingdraft", "GuanYixuan/pyJianYingDraft", "house", None, "tools/media_video_kit.py"),
        ("capcutapi", "sun-guannan/CapCutAPI", "house", None, "tools/media_video_kit.py"),
        ("moneyprinterturbo", "harry0703/MoneyPrinterTurbo", "house", None, "tools/media_video_kit.py"),
        ("moneyprinter", "FujiwaraChoki/MoneyPrinter", "house", None, "tools/media_video_kit.py"),
        ("vimax", "HKUDS/ViMax", "house", None, "tools/media_video_kit.py"),
        ("shortgpt", "RayVentura/ShortGPT", "pip-optional", "shortgpt", "tools/media_video_kit.py"),
        ("ai-yt-shorts-gen", "SamurAIGPT/AI-Youtube-Shorts-Generator", "house", None, "tools/media_video_kit.py"),
        ("funclip", "modelscope/FunClip", "house", None, "tools/media_video_kit.py"),
        ("captacity", "unconv/captacity", "pip-optional", "captacity", "tools/media_video_kit.py"),
    ],
    "7C": [  # youtube / pipeline (40-45, 52)
        ("youtube-api-samples", "youtube/api-samples", "ref", None, "tools/media_youtube_kit.py"),
        ("google-api-client", "googleapis/google-api-python-client", "pip", "google-api-python-client", "tools/media_youtube_kit.py"),
        ("yt-transcript-api", "jdepoix/youtube-transcript-api", "pip", "youtube-transcript-api", "tools/media_youtube_kit.py"),
        ("youtube-upload", "tokland/youtube-upload", "house", None, "tools/media_youtube_kit.py"),
        ("mediapipe", "google-ai-edge/mediapipe", "pip-optional", "mediapipe", "tools/media_youtube_kit.py"),
        ("liveportrait", "KwaiVGI/LivePortrait", "heavy-defer", None, "tools/media_youtube_kit.py"),
    ],
    "7D": [  # TTS / voice / audio fx (56-70, 77-88)
        ("coqui-tts", "coqui-ai/TTS", "pip-optional", "TTS", "tools/media_tts_kit.py"),
        ("piper", "rhasspy/piper", "house", None, "tools/media_tts_kit.py"),
        ("kokoro", "hexgrad/kokoro", "pip-optional", "kokoro", "tools/media_tts_kit.py"),
        ("f5-tts", "SWivid/F5-TTS", "heavy-defer", None, "tools/media_tts_kit.py"),
        ("gpt-sovits", "RVC-Boss/GPT-SoVITS", "heavy-defer", None, "tools/media_tts_kit.py"),
        ("fish-speech", "fishaudio/fish-speech", "heavy-defer", None, "tools/media_tts_kit.py"),
        ("openvoice", "myshell-ai/OpenVoice", "heavy-defer", None, "tools/media_tts_kit.py"),
        ("bark", "suno-ai/bark", "heavy-defer", None, "tools/media_tts_kit.py"),
        ("chattts", "2noise/ChatTTS", "heavy-defer", None, "tools/media_tts_kit.py"),
        ("dia", "nari-labs/dia", "heavy-defer", None, "tools/media_tts_kit.py"),
        ("tortoise-tts", "neonbjb/tortoise-tts", "heavy-defer", None, "tools/media_tts_kit.py"),
        ("rvc", "RVC-Project/Retrieval-based-Voice-Conversion-WebUI", "heavy-defer", None, "tools/media_tts_kit.py"),
        ("elevenlabs-sdk", "elevenlabs/elevenlabs-python", "pip", "elevenlabs", "tools/media_tts_kit.py"),
        ("openai-python", "openai/openai-python", "dedupe", None, "tools/media_tts_kit.py"),
        ("wav2lip", "Rudrabha/Wav2Lip", "heavy-defer", None, "tools/media_tts_kit.py"),
        ("sadtalker", "OpenTalker/SadTalker", "heavy-defer", None, "tools/media_tts_kit.py"),
        ("deepfilternet", "Rikorose/DeepFilterNet", "pip-optional", "deepfilternet", "tools/media_tts_kit.py"),
        ("resemble-enhance", "resemble-ai/resemble-enhance", "heavy-defer", None, "tools/media_tts_kit.py"),
        ("ffmpeg-normalize", "slhck/ffmpeg-normalize", "pip-optional", "ffmpeg-normalize", "tools/media_tts_kit.py"),
        ("pyloudnorm", "csteinmetz1/pyloudnorm", "pip", "pyloudnorm", "tools/media_tts_kit.py"),
        ("pydub", "jiaaro/pydub", "pip", "pydub", "tools/media_tts_kit.py"),
        ("pedalboard", "spotify/pedalboard", "pip", "pedalboard", "tools/media_tts_kit.py"),
        ("librosa", "librosa/librosa", "pip", "librosa", "tools/media_tts_kit.py"),
        ("demucs", "facebookresearch/demucs", "heavy-defer", None, "tools/media_tts_kit.py"),
        ("uvr", "Anjok07/ultimatevocalremovergui", "heavy-defer", None, "tools/media_tts_kit.py"),
        ("spleeter", "deezer/spleeter", "heavy-defer", None, "tools/media_tts_kit.py"),
        ("buzz", "chidiwilliams/buzz", "house", None, "tools/media_tts_kit.py"),
        ("audiocraft", "facebookresearch/audiocraft", "heavy-defer", None, "tools/media_tts_kit.py"),
    ],
    "7E": [  # asr + music + subs (71-76, 89-127)
        ("whisper", "openai/whisper", "pip", "openai-whisper", "tools/media_asr_kit.py"),
        ("faster-whisper", "SYSTRAN/faster-whisper", "pip-optional", "faster-whisper", "tools/media_asr_kit.py"),
        ("whisper-cpp", "ggml-org/whisper.cpp", "house", None, "tools/media_asr_kit.py"),
        ("whisperx", "m-bain/whisperX", "pip-optional", "whisperx", "tools/media_asr_kit.py"),
        ("pyannote", "pyannote/pyannote-audio", "heavy-defer", None, "tools/media_asr_kit.py"),
        ("stable-ts", "jianfch/stable-ts", "pip-optional", "stable-ts", "tools/media_asr_kit.py"),
        ("whisper-timestamped", "linto-ai/whisper-timestamped", "pip-optional", "whisper-timestamped", "tools/media_asr_kit.py"),
        ("stable-audio-tools", "Stability-AI/stable-audio-tools", "heavy-defer", None, "tools/media_music_kit.py"),
        ("ace-step", "ace-step/ACE-Step", "heavy-defer", None, "tools/media_music_kit.py"),
        ("yue", "multimodal-art-projection/YuE", "heavy-defer", None, "tools/media_music_kit.py"),
        ("diffrhythm", "ASLP-lab/DiffRhythm", "heavy-defer", None, "tools/media_music_kit.py"),
        ("magenta", "magenta/magenta", "heavy-defer", None, "tools/media_music_kit.py"),
        ("ddsp", "magenta/ddsp", "heavy-defer", None, "tools/media_music_kit.py"),
        ("riffusion", "riffusion/riffusion-hobby", "house", None, "tools/media_music_kit.py"),
        ("basic-pitch", "spotify/basic-pitch", "pip-optional", "basic-pitch", "tools/media_music_kit.py"),
        ("music21", "cuthbertLab/music21", "pip", "music21", "tools/media_music_kit.py"),
        ("pretty-midi", "craffel/pretty-midi", "pip", "pretty_midi", "tools/media_music_kit.py"),
        ("mido", "mido/mido", "pip", "mido", "tools/media_music_kit.py"),
        ("audioldm", "haoheliu/AudioLDM", "heavy-defer", None, "tools/media_music_kit.py"),
        ("audioldm2", "haoheliu/AudioLDM2", "heavy-defer", None, "tools/media_music_kit.py"),
        ("tango", "declare-lab/tango", "heavy-defer", None, "tools/media_music_kit.py"),
        ("mmaudio", "hkchengrex/MMAudio", "heavy-defer", None, "tools/media_music_kit.py"),
        ("freesound-api", "MTG/freesound-python", "pip", "freesound-python", "tools/media_music_kit.py"),
        ("essentia", "MTG/essentia", "heavy-defer", None, "tools/media_music_kit.py"),
        ("subtitle-edit", "SubtitleEdit/subtitleedit", "house", None, "tools/media_sub_kit.py"),
        ("aegisub", "Aegisub/Aegisub", "house", None, "tools/media_sub_kit.py"),
        ("pyonfx", "CoffeeStraw/PyonFX", "house", None, "tools/media_sub_kit.py"),
        ("srt", "cdown/srt", "pip", "srt", "tools/media_sub_kit.py"),
        ("pysrt", "byroot/pysrt", "pip", "pysrt", "tools/media_sub_kit.py"),
        ("webvtt-py", "glut23/webvtt-py", "pip", "webvtt", "tools/media_sub_kit.py"),
        ("pycaption", "pbs/pycaption", "pip", "pycaption", "tools/media_sub_kit.py"),
        ("libretranslate", "LibreTranslate/LibreTranslate", "house", None, "tools/media_sub_kit.py"),
        ("argos-translate", "argosopentech/argos-translate", "pip", "argos-translate", "tools/media_sub_kit.py"),
        ("seamlessm4t", "facebookresearch/seamless_communication", "heavy-defer", None, "tools/media_sub_kit.py"),
    ],
    "7F": [  # image / video-diffusion (128-150)
        ("comfyui", "comfyanonymous/ComfyUI", "house", None, "tools/media_image_kit.py"),
        ("sd-webui", "AUTOMATIC1111/stable-diffusion-webui", "house", None, "tools/media_image_kit.py"),
        ("flux", "black-forest-labs/flux", "heavy-defer", None, "tools/media_image_kit.py"),
        ("diffusers", "huggingface/diffusers", "pip-optional", "diffusers", "tools/media_image_kit.py"),
        ("fooocus", "lllyasviel/Fooocus", "house", None, "tools/media_image_kit.py"),
        ("invokeai", "invoke-ai/InvokeAI", "house", None, "tools/media_image_kit.py"),
        ("controlnet", "lllyasviel/ControlNet", "heavy-defer", None, "tools/media_image_kit.py"),
        ("rembg", "danielgatis/rembg", "pip", "rembg", "tools/media_image_kit.py"),
        ("segment-anything", "facebookresearch/segment-anything", "heavy-defer", None, "tools/media_image_kit.py"),
        ("real-esrgan", "xinntao/Real-ESRGAN", "heavy-defer", None, "tools/media_image_kit.py"),
        ("gfpgan", "TencentARC/GFPGAN", "heavy-defer", None, "tools/media_image_kit.py"),
        ("pillow", "python-pillow/Pillow", "dedupe", None, "tools/media_image_kit.py"),
        ("fabric-js", "fabricjs/fabric.js", "house", None, "tools/media_image_kit.py"),
        ("penpot", "penpot/penpot", "heavy-defer", None, "tools/media_image_kit.py"),
        ("gimp", "GNOME/gimp", "heavy-defer", None, "tools/media_image_kit.py"),
        ("wan21", "Wan-Video/Wan2.1", "heavy-defer", None, "tools/media_viddiff_kit.py"),
        ("hunyuanvideo", "Tencent-Hunyuan/HunyuanVideo", "heavy-defer", None, "tools/media_viddiff_kit.py"),
        ("ltx-video", "Lightricks/LTX-Video", "heavy-defer", None, "tools/media_viddiff_kit.py"),
        ("cogvideo", "THUDM/CogVideo", "heavy-defer", None, "tools/media_viddiff_kit.py"),
        ("mochi", "genmoai/mochi", "heavy-defer", None, "tools/media_viddiff_kit.py"),
        ("animatediff", "guoyww/AnimateDiff", "heavy-defer", None, "tools/media_viddiff_kit.py"),
        ("open-sora", "hpcaitech/Open-Sora", "heavy-defer", None, "tools/media_viddiff_kit.py"),
        ("awesome-video-diffusion", "ChenHsing/Awesome-Video-Diffusion-Models", "ref", None, "tools/media_viddiff_kit.py"),
    ],
    "7G": [  # agent frameworks + vector DBs + media binaries (list items 1-16, etc.)
        ("langgraph", "langchain-ai/langgraph", "pip-optional", "langgraph", "tools/ai_builder_kit.py"),
        ("crewai", "crewAIInc/crewAI", "pip-optional", "crewai", "tools/ai_builder_kit.py"),
        ("autogen", "microsoft/autogen", "pip-optional", "autogen", "tools/ai_builder_kit.py"),
        ("openai-agents-sdk", "openai/openai-agents-python", "pip-optional", "openai-agents", "tools/ai_builder_kit.py"),
        ("llamaindex", "run-llama/llama_index", "pip-optional", "llama-index", "tools/ai_builder_kit.py"),
        ("chroma", "chroma-core/chroma", "pip-optional", "chromadb", "tools/ai_builder_kit.py"),
        ("mem0", "mem0ai/mem0", "pip-optional", "mem0", "tools/ai_builder_kit.py"),
        ("qdrant", "qdrant/qdrant", "house", None, "tools/ai_builder_kit.py"),
        ("mcp-servers", "modelcontextprotocol/servers", "ref", None, "tools/ai_builder_kit.py"),
        ("ffmpeg", "FFmpeg/FFmpeg", "heavy-defer", None, "tools/media_video_kit.py"),
        ("opencv", "opencv/opencv", "pip-optional", "opencv-python", "tools/media_video_kit.py"),
        ("activepieces", "activepieces/activepieces", "heavy-defer", None, "tools/api_kit.py"),
        ("obs-studio", "obsproject/obs-studio", "heavy-defer", None, "tools/media_video_kit.py"),
        ("blender", "blender/blender", "heavy-defer", None, "tools/media_video_kit.py"),
        ("natron", "NatronGitHub/Natron", "heavy-defer", None, "tools/media_video_kit.py"),
        ("adobe-cep-samples", "Adobe-CEP/Samples", "ref", None, "tools/media_video_kit.py"),
        ("audacity", "audacity/audacity", "heavy-defer", None, "tools/media_tts_kit.py"),
        ("ardour", "Ardour/ardour", "heavy-defer", None, "tools/media_music_kit.py"),
        ("lmms", "LMMS/lmms", "heavy-defer", None, "tools/media_music_kit.py"),
        ("sonic-pi", "sonic-pi-net/sonic-pi", "heavy-defer", None, "tools/media_music_kit.py"),
        ("fluidsynth", "FluidSynth/fluidsynth", "heavy-defer", None, "tools/media_music_kit.py"),
        ("surge-xt", "surge-synthesizer/surge", "heavy-defer", None, "tools/media_music_kit.py"),
        ("dexed", "asb2m10/dexed", "heavy-defer", None, "tools/media_music_kit.py"),
        ("cardinal", "DISTRHO/Cardinal", "heavy-defer", None, "tools/media_music_kit.py"),
        ("juce", "juce-framework/JUCE", "ref", None, "tools/media_music_kit.py"),
        ("sws-extension", "reaper-oss/sws", "heavy-defer", None, "tools/media_music_kit.py"),
    ],
    # ---- Wave-8: latest 101-repo marketing/SEO/CRM/social/analytics list ----
    "8A": [  # agents/frameworks/automation still missing
        ("langchain", "langchain-ai/langchain", "pip-optional", "langchain", "tools/ai_builder_kit.py"),
        ("autogpt", "Significant-Gravitas/AutoGPT", "pip-optional", None, "tools/ai_builder_kit.py"),
        ("anthropic-skills", "anthropics/skills", "ref", None, "tools/ai_builder_kit.py"),
        ("browser-use", "browser-use/browser-use", "pip-optional", "browser-use", "tools/ai_builder_kit.py"),
        ("gpt-researcher", "assafelovic/gpt-researcher", "pip-optional", None, "tools/ai_builder_kit.py"),
        ("automatisch", "automatisch/automatisch", "heavy-defer", None, "tools/api_kit.py"),
        ("huginn", "huginn/huginn", "heavy-defer", None, "tools/api_kit.py"),
        ("milvus", "milvus-io/milvus", "heavy-defer", None, "tools/ai_builder_kit.py"),
        ("langfuse", "langfuse/langfuse", "heavy-defer", None, "tools/ai_builder_kit.py"),
        ("promptfoo", "promptfoo/promptfoo", "heavy-defer", None, "tools/ai_builder_kit.py"),
    ],
    "8B": [  # ads + MMM/causal marketing science
        ("facebook-business-sdk", "facebook/facebook-python-business-sdk", "pip-optional", "facebook-business", "tools/marketing_data_kit.py"),
        ("google-ads-python", "googleads/google-ads-python", "pip-optional", "google-ads", "tools/marketing_data_kit.py"),
        ("google-ads-php", "googleads/google-ads-php", "ref", None, "tools/marketing_data_kit.py"),
        ("tiktok-business-sdk", "tiktok/tiktok-business-api-sdk", "ref", None, "tools/marketing_data_kit.py"),
        ("google-meridian", "google/meridian", "pip-optional", None, "tools/marketing_data_kit.py"),
        ("robyn", "facebookexperimental/Robyn", "pip-optional", None, "tools/marketing_data_kit.py"),
        ("pymc-marketing", "pymc-labs/pymc-marketing", "pip-optional", "pymc-marketing", "tools/marketing_data_kit.py"),
        ("causalimpact", "google/CausalImpact", "pip-optional", None, "tools/marketing_data_kit.py"),
        ("causalml", "uber/causalml", "pip-optional", None, "tools/marketing_data_kit.py"),
        ("lifetimes", "CamDavidsonPilon/lifetimes", "pip", "lifetimes", "tools/marketing_data_kit.py"),
        ("prophet", "facebook/prophet", "pip-optional", "prophet", "tools/marketing_data_kit.py"),
    ],
    "8C": [  # SEO/crawl + publishing/link tools
        ("lighthouse", "GoogleChrome/lighthouse", "house", None, "tools/marketing_data_kit.py"),
        ("unlighthouse", "harlan-zw/unlighthouse", "heavy-defer", None, "tools/marketing_data_kit.py"),
        ("advertools", "eliasdabbas/advertools", "pip-optional", "advertools", "tools/marketing_data_kit.py"),
        ("python-seo-analyzer", "sethblack/python-seo-analyzer", "pip-optional", None, "tools/marketing_data_kit.py"),
        ("google-searchconsole", "joshcarty/google-searchconsole", "pip-optional", None, "tools/marketing_data_kit.py"),
        ("wordpress-seo", "Yoast/wordpress-seo", "ref", None, "tools/marketing_data_kit.py"),
        ("next-seo", "garmeeh/next-seo", "ref", None, "tools/marketing_data_kit.py"),
        ("crawlee", "apify/crawlee", "pip-optional", "crawlee", "tools/marketing_data_kit.py"),
        ("scrapy", "scrapy/scrapy", "pip-optional", "scrapy", "tools/marketing_data_kit.py"),
        ("firecrawl", "firecrawl/firecrawl", "pip-optional", "firecrawl-py", "tools/marketing_data_kit.py"),
        ("serpapi-python", "serpapi/google-search-results-python", "pip-optional", None, "tools/marketing_data_kit.py"),
        ("postiz-app", "gitroomhq/postiz-app", "heavy-defer", None, "tools/social_kit.py"),
        ("mixpost", "inovector/mixpost", "heavy-defer", None, "tools/social_kit.py"),
    ],
    "8D": [  # email/newsletter/self-host SaaS
        ("listmonk", "knadh/listmonk", "heavy-defer", None, "tools/api_kit.py"),
        ("mautic", "mautic/mautic", "heavy-defer", None, "tools/api_kit.py"),
        ("dittofeed", "dittofeed/dittofeed", "heavy-defer", None, "tools/api_kit.py"),
        ("keila", "pentacent/keila", "heavy-defer", None, "tools/api_kit.py"),
        ("sendportal", "sendportal/sendportal", "heavy-defer", None, "tools/api_kit.py"),
        ("postal", "postalserver/postal", "heavy-defer", None, "tools/api_kit.py"),
        ("novu", "novuhq/novu", "heavy-defer", None, "tools/api_kit.py"),
        ("dub", "dubinc/dub", "heavy-defer", None, "tools/api_kit.py"),
        ("shlink", "shlinkio/shlink", "heavy-defer", None, "tools/api_kit.py"),
        ("yourls", "YOURLS/YOURLS", "ref", None, "tools/api_kit.py"),
        ("kutt", "thedevs-network/kutt", "heavy-defer", None, "tools/api_kit.py"),
        ("lago", "getlago/lago", "heavy-defer", None, "tools/api_kit.py"),
        ("instaloader", "instaloader/instaloader", "pip-optional", "instaloader", "tools/social_kit.py"),
        ("tiktok-api", "davidteather/TikTok-Api", "pip-optional", None, "tools/social_kit.py"),
        ("yt-dlp", "yt-dlp/yt-dlp", "pip-optional", "yt-dlp", "tools/media_video_kit.py"),
    ],
    "8E": [  # page-builders/experiment/e-commerce/CRM/chat/forum
        ("builder-io", "BuilderIO/builder", "heavy-defer", None, "tools/web_dev_kit.py"),
        ("puck", "measuredco/puck", "heavy-defer", None, "tools/web_dev_kit.py"),
        ("formbricks", "formbricks/formbricks", "heavy-defer", None, "tools/api_kit.py"),
        ("growthbook", "growthbook/growthbook", "heavy-defer", None, "tools/api_kit.py"),
        ("openreplay", "openreplay/openreplay", "heavy-defer", None, "tools/api_kit.py"),
        ("calcom", "calcom/cal.com", "heavy-defer", None, "tools/api_kit.py"),
        ("medusa", "medusajs/medusa", "heavy-defer", None, "tools/ecom_kit.py"),
        ("saleor", "saleor/saleor", "heavy-defer", None, "tools/ecom_kit.py"),
        ("twenty-crm", "twentyhq/twenty", "heavy-defer", None, "tools/api_kit.py"),
        ("frappe-crm", "frappe/crm", "heavy-defer", None, "tools/api_kit.py"),
        ("suitecrm", "salesagility/SuiteCRM", "heavy-defer", None, "tools/api_kit.py"),
        ("discourse", "discourse/discourse", "heavy-defer", None, "tools/api_kit.py"),
        ("flarum", "flarum/flarum", "heavy-defer", None, "tools/api_kit.py"),
        ("rocketchat", "RocketChat/Rocket.Chat", "heavy-defer", None, "tools/social_kit.py"),
        ("mattermost", "mattermost/mattermost", "heavy-defer", None, "tools/social_kit.py"),
        ("zulip", "zulip/zulip", "heavy-defer", None, "tools/social_kit.py"),
        ("chatwoot", "chatwoot/chatwoot", "heavy-defer", None, "tools/api_kit.py"),
        ("apache-answer", "apache/answer", "heavy-defer", None, "tools/api_kit.py"),
        ("discord-js", "discordjs/discord.js", "ref", None, "tools/social_kit.py"),
        ("discord-py", "Rapptz/discord.py", "pip-optional", "discord.py", "tools/social_kit.py"),
        ("python-telegram-bot", "python-telegram-bot/python-telegram-bot", "pip-optional", "python-telegram-bot", "tools/social_kit.py"),
    ],
    "8F": [  # product analytics + BI + flagging + ERP + prompt resources
        ("posthog", "PostHog/posthog", "heavy-defer", None, "tools/api_kit.py"),
        ("matomo", "matomo-org/matomo", "heavy-defer", None, "tools/api_kit.py"),
        ("plausible", "plausible/analytics", "heavy-defer", None, "tools/api_kit.py"),
        ("umami", "umami-software/umami", "heavy-defer", None, "tools/api_kit.py"),
        ("metabase", "metabase/metabase", "heavy-defer", None, "tools/api_kit.py"),
        ("superset", "apache/superset", "heavy-defer", None, "tools/api_kit.py"),
        ("airbyte", "airbytehq/airbyte", "heavy-defer", None, "tools/api_kit.py"),
        ("unleash", "Unleash/unleash", "heavy-defer", None, "tools/api_kit.py"),
        ("odoo", "odoo/odoo", "heavy-defer", None, "tools/api_kit.py"),
        ("prompt-engineering-guide", "dair-ai/Prompt-Engineering-Guide", "ref", None, "tools/ai_builder_kit.py"),
        ("awesome-chatgpt-prompts", "f/awesome-chatgpt-prompts", "ref", None, "tools/ai_builder_kit.py"),
    ],
    # ---- Wave-9T: translation / speech / i18n / subtitles mega-list (101 repos) ----
    "9T-A": [  # MT + translation core
        ("translation-agent", "andrewyng/translation-agent", "pip-optional", "translation-agent", "tools/translation_kit.py"),
        ("indictrans2", "AI4Bharat/IndicTrans2", "heavy-defer", None, "tools/translation_kit.py"),
        ("fairseq-nllb", "facebookresearch/fairseq", "heavy-defer", None, "tools/translation_kit.py"),
        ("seamless-communication", "facebookresearch/seamless_communication", "heavy-defer", None, "tools/translation_kit.py"),
        ("opus-mt", "Helsinki-NLP/Opus-MT", "ref", None, "tools/translation_kit.py"),
        ("libretranslate", "LibreTranslate/LibreTranslate", "pip-optional", "libretranslate", "tools/translation_kit.py"),
        ("argos-translate", "argosopentech/argos-translate", "pip-optional", "argostranslate", "tools/translation_kit.py"),
        ("opennmt-py", "OpenNMT/OpenNMT-py", "pip-optional", "OpenNMT-py", "tools/translation_kit.py"),
        ("ctranslate2", "OpenNMT/CTranslate2", "pip-optional", "ctranslate2", "tools/translation_kit.py"),
        ("marian", "marian-nmt/marian", "heavy-defer", None, "tools/translation_kit.py"),
        ("bilingual-book-maker", "yihong0618/bilingual_book_maker", "pip-optional", "bilingual_book_maker", "tools/translation_kit.py"),
        ("deepl-python", "DeepLcom/deepl-python", "pip", "deepl", "tools/translation_kit.py"),
        ("transformers", "huggingface/transformers", "pip-optional", "transformers", "tools/translation_kit.py"),
        ("sentencepiece", "google/sentencepiece", "pip", "sentencepiece", "tools/translation_kit.py"),
        ("comet", "Unbabel/COMET", "pip-optional", "unbabel-comet", "tools/translation_kit.py"),
        ("sacrebleu", "mjpost/sacrebleu", "pip", "sacrebleu", "tools/translation_kit.py"),
        ("mt-metrics-eval", "google-research/mt-metrics-eval", "ref", None, "tools/translation_kit.py"),
        ("flores", "facebookresearch/flores", "ref", None, "tools/translation_kit.py"),
    ],
    "9T-B": [  # ASR / speech recognition
        ("whisper", "openai/whisper", "pip-optional", "openai-whisper", "tools/speech_asr_kit.py"),
        ("faster-whisper", "SYSTRAN/faster-whisper", "pip-optional", "faster-whisper", "tools/speech_asr_kit.py"),
        ("whisper-cpp", "ggml-org/whisper.cpp", "heavy-defer", None, "tools/speech_asr_kit.py"),
        ("whisperlive", "collabora/WhisperLive", "pip-optional", "whisper-live", "tools/speech_asr_kit.py"),
        ("whisper-streaming", "ufal/whisper_streaming", "ref", None, "tools/speech_asr_kit.py"),
        ("vosk-api", "alphacep/vosk-api", "pip-optional", "vosk", "tools/speech_asr_kit.py"),
        ("speechbrain", "speechbrain/speechbrain", "pip-optional", "speechbrain", "tools/speech_asr_kit.py"),
        ("espnet", "espnet/espnet", "heavy-defer", None, "tools/speech_asr_kit.py"),
        ("kaldi", "kaldi-asr/kaldi", "heavy-defer", None, "tools/speech_asr_kit.py"),
        ("pyannote-audio", "pyannote/pyannote-audio", "pip-optional", "pyannote-audio", "tools/speech_asr_kit.py"),
        ("indicwhisper", "AI4Bharat/IndicWhisper", "ref", None, "tools/speech_asr_kit.py"),
        ("speech-recognition", "Uberi/speech_recognition", "pip", "SpeechRecognition", "tools/speech_asr_kit.py"),
        ("common-voice", "common-voice/common-voice", "ref", None, "tools/speech_asr_kit.py"),
    ],
    "9T-C": [  # TTS + voice agents
        ("coqui-tts", "coqui-ai/TTS", "pip-optional", "TTS", "tools/media_tts_kit.py"),
        ("piper", "rhasspy/piper", "pip-optional", "piper-tts", "tools/media_tts_kit.py"),
        ("bark", "suno-ai/bark", "heavy-defer", None, "tools/media_tts_kit.py"),
        ("openvoice", "myshell-ai/OpenVoice", "heavy-defer", None, "tools/media_tts_kit.py"),
        ("espeak-ng", "espeak-ng/espeak-ng", "ref", None, "tools/media_tts_kit.py"),
        ("indic-tts", "AI4Bharat/Indic-TTS", "ref", None, "tools/media_tts_kit.py"),
        ("pipecat", "pipecat-ai/pipecat", "pip-optional", "pipecat-ai", "tools/media_tts_kit.py"),
        ("livekit-agents", "livekit/agents", "pip-optional", "livekit-agents", "tools/media_tts_kit.py"),
        ("streamspeech", "ictnlp/StreamSpeech", "ref", None, "tools/media_tts_kit.py"),
    ],
    "9T-D": [  # i18n / l10n platforms + libraries
        ("lingo-dev", "lingodotdev/lingo.dev", "ref", None, "tools/i18n_kit.py"),
        ("weblate", "WeblateOrg/weblate", "heavy-defer", None, "tools/i18n_kit.py"),
        ("pontoon", "mozilla/pontoon", "heavy-defer", None, "tools/i18n_kit.py"),
        ("tolgee-platform", "tolgee/tolgee-platform", "heavy-defer", None, "tools/i18n_kit.py"),
        ("translate-toolkit", "translate/translate", "pip-optional", "translate-toolkit", "tools/i18n_kit.py"),
        ("cldr", "unicode-org/cldr", "ref", None, "tools/i18n_kit.py"),
        ("icu", "unicode-org/icu", "heavy-defer", None, "tools/i18n_kit.py"),
        ("message-format-wg", "unicode-org/message-format-wg", "ref", None, "tools/i18n_kit.py"),
        ("fluent", "projectfluent/fluent", "ref", None, "tools/i18n_kit.py"),
        ("babel", "python-babel/babel", "pip", "babel", "tools/i18n_kit.py"),
        ("formatjs", "formatjs/formatjs", "ref", None, "tools/i18n_kit.py"),
        ("i18next", "i18next/i18next", "ref", None, "tools/i18n_kit.py"),
        ("react-i18next", "i18next/react-i18next", "ref", None, "tools/i18n_kit.py"),
        ("js-lingui", "lingui/js-lingui", "ref", None, "tools/i18n_kit.py"),
        ("vue-i18n", "intlify/vue-i18n", "ref", None, "tools/i18n_kit.py"),
        ("ruby-i18n", "ruby-i18n/i18n", "ref", None, "tools/i18n_kit.py"),
        ("crowdin-cli", "crowdin/crowdin-cli", "ref", None, "tools/i18n_kit.py"),
    ],
    "9T-E": [  # subtitles / video-translation / forced alignment
        ("videolingo", "Huanshere/VideoLingo", "ref", None, "tools/subtitle_kit.py"),
        ("krillin-ai", "KrillinAI/KrillinAI", "ref", None, "tools/subtitle_kit.py"),
        ("pyvideotrans", "jianchang512/pyvideotrans", "ref", None, "tools/subtitle_kit.py"),
        ("subsai", "absadiki/subsai", "pip-optional", "subsai", "tools/subtitle_kit.py"),
        ("whisperx", "m-bain/whisperX", "pip-optional", "whisperx", "tools/subtitle_kit.py"),
        ("stable-ts", "jianfch/stable-ts", "pip-optional", "stable-ts", "tools/subtitle_kit.py"),
        ("whisper-timestamped", "linto-ai/whisper-timestamped", "pip-optional", "whisper-timestamped", "tools/subtitle_kit.py"),
        ("ffsubsync", "smacke/ffsubsync", "pip-optional", "ffsubsync", "tools/subtitle_kit.py"),
        ("subtitleedit", "SubtitleEdit/subtitleedit", "heavy-defer", None, "tools/subtitle_kit.py"),
        ("aegisub", "Aegisub/Aegisub", "heavy-defer", None, "tools/subtitle_kit.py"),
        ("srt", "cdown/srt", "pip", "srt", "tools/subtitle_kit.py"),
        ("pysrt", "byroot/pysrt", "pip", "pysrt", "tools/subtitle_kit.py"),
        ("aeneas", "readbeyond/aeneas", "heavy-defer", None, "tools/subtitle_kit.py"),
        ("montreal-forced-aligner", "MontrealCorpusTools/Montreal-Forced-Aligner", "pip-optional", "montreal-forced-aligner", "tools/subtitle_kit.py"),
        ("gentle", "lowerquality/gentle", "heavy-defer", None, "tools/subtitle_kit.py"),
        ("ffmpeg", "FFmpeg/FFmpeg", "heavy-defer", None, "tools/subtitle_kit.py"),
        ("ffmpeg-python", "kkroening/ffmpeg-python", "pip-optional", "ffmpeg-python", "tools/subtitle_kit.py"),
        ("yt-dlp", "yt-dlp/yt-dlp", "pip-optional", "yt-dlp", "tools/subtitle_kit.py"),
    ],
    "9T-F": [  # learning + NLP + Indic + LLM runtimes
        ("anki", "ankitects/anki", "heavy-defer", None, "tools/learn_kit.py"),
        ("fsrs4anki", "open-spaced-repetition/fsrs4anki", "ref", None, "tools/learn_kit.py"),
        ("py-fsrs", "open-spaced-repetition/py-fsrs", "pip", "fsrs", "tools/learn_kit.py"),
        ("awesome-fsrs", "open-spaced-repetition/awesome-fsrs", "ref", None, "tools/learn_kit.py"),
        ("halflife-regression", "duolingo/halflife-regression", "ref", None, "tools/learn_kit.py"),
        ("languagetool", "languagetool-org/languagetool", "heavy-defer", None, "tools/i18n_kit.py"),
        ("language-tool-python", "jxmorris12/language_tool_python", "pip", "language-tool-python", "tools/i18n_kit.py"),
        ("phonemizer", "bootphon/phonemizer", "pip-optional", "phonemizer", "tools/speech_asr_kit.py"),
        ("spacy", "explosion/spaCy", "pip-optional", "spacy", "tools/translation_kit.py"),
        ("stanza", "stanfordnlp/stanza", "pip-optional", "stanza", "tools/translation_kit.py"),
        ("nltk", "nltk/nltk", "pip-optional", "nltk", "tools/translation_kit.py"),
        ("urduhack", "urduhack/urduhack", "pip-optional", "urduhack", "tools/translation_kit.py"),
        ("indic-nlp-library", "anoopkunchukuttan/indic_nlp_library", "pip-optional", "indic-nlp-library", "tools/translation_kit.py"),
        ("indicxlit", "AI4Bharat/IndicXlit", "ref", None, "tools/translation_kit.py"),
        ("indicbert", "AI4Bharat/IndicBERT", "ref", None, "tools/translation_kit.py"),
        ("indicnlp-catalog", "AI4Bharat/indicnlp_catalog", "ref", None, "tools/translation_kit.py"),
        ("camel-tools", "CAMeL-Lab/camel_tools", "pip-optional", "camel-tools", "tools/translation_kit.py"),
        ("arabert", "aub-mind/arabert", "ref", None, "tools/translation_kit.py"),
        ("langchain", "langchain-ai/langchain", "dedupe", None, "tools/ai_builder_kit.py"),
        ("langgraph", "langchain-ai/langgraph", "dedupe", None, "tools/ai_builder_kit.py"),
        ("autogen", "microsoft/autogen", "dedupe", None, "tools/ai_builder_kit.py"),
        ("crewai", "crewAIInc/crewAI", "dedupe", None, "tools/ai_builder_kit.py"),
        ("llama-index", "run-llama/llama_index", "dedupe", None, "tools/ai_builder_kit.py"),
        ("ollama", "ollama/ollama", "dedupe", None, "tools/ai_builder_kit.py"),
        ("llama-cpp", "ggml-org/llama.cpp", "dedupe", None, "tools/ai_builder_kit.py"),
        ("vllm", "vllm-project/vllm", "heavy-defer", None, "tools/ai_builder_kit.py"),
    ],
}

# Category → shared adapter mapping (for remaining 200+ repos in later waves)
CATEGORY_ADAPTERS = {
    "web-dev": "tools/web_dev_kit.py",           # react/next/vue/svelte/tailwind/shadcn/express/nest
    "backend": "tools/backend_kit.py",           # django/fastapi/laravel
    "mobile": "tools/mobile_kit.py",             # flutter/react-native/expo/android
    "languages": "tools/lang_kit.py",            # cpython/go/rust/rustlings/cpp-guidelines
    "learning": "tools/learn_kit.py",            # roadmap/freecodecamp/50projects/coding-interview
    "ecommerce": "tools/ecom_kit.py",            # magento/woocommerce/shopify medusa etc
    "game": "tools/game_kit.py",                 # godot/bevy/phaser etc
    "web3": "tools/web3_kit.py",                 # solidity/foundry/openzeppelin
    "devops": "tools/devops_kit.py",             # docker/k8s/terraform/ansible
    "api": "tools/api_kit.py",                   # postman/insomnia/bruno/openapi
    "ai-builders": "tools/ai_builder_kit.py",    # gpt4all/jan/anything-llm/lobe-chat
    "testing": "tools/testing_kit.py",           # playwright/cypress/vitest/pytest plugins
    "baas": "tools/baas_kit.py",                 # supabase/appwrite/firebase-alt/nhost/pocketbase
    "database": "tools/db_kit.py",               # sqlite/prisma/drizzle/redis-ui etc
    "iot": "tools/iot_kit.py",                   # tasmota/esphome/home-assistant etc
}


def load_state() -> dict:
    if STATE.exists():
        return json.loads(STATE.read_text(encoding="utf-8"))
    return {"done": {}, "pending": {}, "log": []}


def save_state(st: dict) -> None:
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(st, indent=2, ensure_ascii=False),
                     encoding="utf-8")


def plan() -> str:
    lines = ["== BATCH-222 PLAN =="]
    st = load_state()
    done_ct = len(st.get("done", {}))
    lines.append(f"Done so far: {done_ct}")
    for wave, repos in WAVES.items():
        d = sum(1 for r in repos if r[0] in st["done"])
        lines.append(f"{wave}: {d}/{len(repos)} done — {[r[0] for r in repos]}")
    lines.append("Adapters ready to build: " + ", ".join(
        c for c, p in CATEGORY_ADAPTERS.items()
        if not (ROOT / p).exists()))
    return "\n".join(lines)


def run_wave(wave: str) -> str:
    st = load_state()
    report = [f"== WAVE {wave} RUN {datetime.now():%H:%M:%S} =="]
    for name, gh, style, pkg, module in WAVES.get(wave, []):
        if name in st["done"]:
            report.append(f"SKIP {name} (done)")
            continue
        if style == "pip" and pkg:
            env = dict(os.environ, TMP=r"D:\oktimas_workspace\tmp",
                       TEMP=r"D:\oktimas_workspace\tmp")
            try:
                subprocess.run(
                    [sys.executable, "-m", "pip", "install", pkg,
                     "--cache-dir", PIP_CACHE, "--quiet"],
                    check=True, timeout=900, env=env)
                report.append(f"OK  {name} pip-installed")
            except Exception as exc:
                report.append(f"DEFER {name}: pip failed ({exc.__class__.__name__})")
                st["pending"][name] = str(exc)
                continue
        elif style == "house":
            report.append(f"PLAN {name} → {module} (adapter to build)")
        elif style == "dedupe":
            report.append(f"SKIP {name} (duplicate entry)")
            st["done"][name] = "dedupe"
            save_state(st)
            continue
        elif style == "pip-optional":
            report.append(f"OPTIONAL {name}: house-adapter + adapter module")
        elif style == "ref":
            report.append(f"REF  {name} → {module} (reference/pattern registered)")
        elif style == "heavy-defer":
            report.append(f"HEAVY {name}: server-scale — pattern-ref only")
        st["done"][name] = {"style": style, "module": module,
                            "ts": datetime.now().isoformat()}
        save_state(st)
    report.append(f"Total done: {len(st['done'])}/222")
    return "\n".join(report)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan", action="store_true")
    ap.add_argument("--run", metavar="WAVE")
    ap.add_argument("--run-all", action="store_true",
                    help="run every wave in order")
    a = ap.parse_args()
    if a.plan:
        print(plan())
    elif a.run_all:
        for w in WAVES:
            print(run_wave(w))
    elif a.run:
        print(run_wave(a.run))
    else:
        print(plan())
