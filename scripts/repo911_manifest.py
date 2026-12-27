#!/usr/bin/env python
"""Build the canonical repo911 manifest from Hassan's 911-list (single source of truth).

Input : docs/repo_queue_parts/batch_911_list_2026-12-07.txt   (911 numbered lines)
Output: docs/repo911/MANIFEST.json                            (911 records)

Every record carries: number, label, display_name, url, owner, repo, slug,
category, flags, notes. Nothing is invented: category comes from an explicit,
auditable rule table; flags come from Hassan's own "(check karo)" marks.

Run: python scripts/repo911_manifest.py
"""
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "docs" / "repo_queue_parts" / "batch_911_list_2026-12-07.txt"
OUT_DIR = ROOT / "docs" / "repo911"
OUT = OUT_DIR / "MANIFEST.json"

# Repos Hassan explicitly asked to verify before trusting ("check karo").
VERIFY_FLAGS = {
    13: "awesome-ai-for-science — verify repo exists/owner",
    106: "awesome-claude-skills (travisvn) — verify repo exists",
    107: "awesome-claude-skills (ComposioHQ) — verify repo exists",
    147: "HunyuanImage-2.1 — verify repo exists",
    655: "NeMo Agent Toolkit — verify repo/name",
    685: "Seed-Coder — verify repo/name",
}

# Ordered category rules: first match wins. Applied to the lowercased label.
CATEGORY_RULES: list[tuple[str, str]] = [
    ("ai-llm-index", r"awesome-(mcp|llm|multimodal|graph-llm|rag|diffusion)|"
                     r"llm-agent-paper|llmops|best-of-(ml-)python|open-llms|"
                     r"llmdatahub|llmsurvey|awesome-ai-|awesome-llm-|"
                     r"awesome-local-llms|awesome-cursorrules|ai-collection|"
                     r"awesome-claude-skills|awesome-ai-tools|"
                     r"efficient-llm|llm-inference|llm-resources|llm-reasoning"),
    ("security", r"security|hacking|pentest|osint|incident-response|threat-intelligence|"
                 r"forensics|malware|fail2ban|lynis|osquery|wazuh|zeek|suricata|"
                 r"vaultwarden|bitwarden|keepassxc|passbolt|infisical|teleport|"
                 r"authentik|zitadel|pocket-id|lldap|kanidm|cryptomator|veracrypt|"
                 r"sops|gocryptfs|personal-security|web-check|age\b"),
    ("dev-tooling", r"awesome-(react|vue|nodejs|typescript|cpp|java|swift|ios|android|"
                    r"flutter|elixir|haskell|scala|ruby|php|dotnet|kotlin|wasm|lua|zig|"
                    r"nix|shell|cli-apps|tmux|vscode|neovim|emacs|readme|actions|"
                    r"for-beginners|jupyter|web-scraping|falsehood|design-patterns|"
                    r"scalability|software-architecture|chaos-engineering|"
                    r"observability|prometheus-alerts|opentelemetry|terraform|"
                    r"serverless|selfhosted-data|algorithms|public-datasets|docker|"
                    r"kubernetes|sysadmin|dataviz)"),
    ("media-gen", r"comfyui|swarmui|stable-diffusion|sd-webui|diffsynth|sd-scripts|"
                  r"nunchaku|omost|layerdiffuse|instantid|reactor|t2i-adapter|brushnet|"
                  r"hunyuan|step-video|recammaster|krita-ai|awesome-comfyui|"
                  r"efficiency-nodes|inspire-pack|wd14|florence2|ltxvideo|"
                  r"framediffusion|animatediff|ipadapter|controlnet|kjnodes|"
                  r"rgthree|essentials|was-node|impact-pack|easy-use|examples\b"),
    ("selfhosted", r"immich|photoprism|jellyfin|navidrome|kavita|komga|calibre|"
                   r"audiobookshelf|sonarr|radarr|prowlarr|lidarr|readarr|bazarr|"
                   r"jackett|flaresolverr|jellyseerr|overseerr|qbittorrent|transmission|"
                   r"aria2|tdarr|handbrake|stash|paperless|mealie|tandoor|grocy|"
                   r"actual|firefly|ghostfolio|nextcloud|owncloud|seafile|syncthing|"
                   r"filebrowser|joplin|memos|linkwarden|karakeep|linkding|wallabag|"
                   r"freshrss|miniflux|archivebox|libkiwix|photoview|librephotos|ente|"
                   r"plane|wekan|kanboard|appflowy|affine|outline|bookstack|wiki|"
                   r"docmost|logseq|siyuan|trilium|hedgedoc|cryptpad|etherpad|"
                   r"jitsi|bigbluebutton|galene|mumble|matterbridge|changedetection|"
                   r"huginn|rsshub|wallos|homebox|shlink|yourls|kutt|dub\b|"
                   r"privatebin|stirling|it-tools|cyberchef|excalidraw|drawio|"
                   r"portainer|coolify|dokploy|caprover|dokku|kamal|pi-hole|"
                   r"uptime-kuma|personal-security|maybe|spacedrive|planka|twenty|"
                   r"documenso|opnform|chatwoot|papermark|cloudreve|alist|"
                   r"dockur|tautulli|kometa|maintainerr|unpackerr|recyclarr|"
                   r"pterodactyl|pelican|linuxgsm|minio|homepage|homarr|dashy|"
                   r"heimdall|casaos|yunohost|runtipi|dockge|truenas|"
                   r"openmediavault|cockpit|radicale|baikal|mailpit|mailhog|postal|"
                   r"mailcow|stalwart|mox\b|himalaya"),
    ("gaming-emulation", r"retroarch|dolphin|pcsx2|rpcs3|ppsspp|duckstation|mgba|"
                         r"melonds|cemu|xemu|flycast|mame|scummvm|openrct2|openttd|"
                         r"cataclysm|luanti|openra|mindustry|wesnoth|supertuxkart|"
                         r"gzdoom|chocolate-doom|dhewm3|ioquake3|ioq3|openxcom|openmw|"
                         r"azahar|snes9x|visualboyadvance|mesen2|bizhawk|fceux|"
                         r"pcsx-redux|mupen64plus|lakka|batocera|retropie|heroic|"
                         r"playnite|sunshine|moonlight|dosbox|js-dos|pioneer|"
                         r"endless-sky|freeciv|unciv|teeworlds|brogue|dcss|crawl|"
                         r"nethack|pokeemerald|pokered|doom|quake|osu|stepmania|"
                         r"trinitycore|azerothcore|vcmi|prism|papermc|velocity|"
                         r"fabric|minecraftforge|geyser|pocketmine|three\.js|"
                         r"babylon|playcanvas|react-three|drei\b|a-frame|ar\.js|"
                         r"openxr|gltf|vulkan|openvr|alvr|wivrn|webxr|model-viewer|"
                         r"vtk\b|pyvista|open3d|trimesh|libigl|cgal|pcl\b|"
                         r"cloudcompare|meshlab|blender|o3de|stride|raylib|sdl\b|"
                         r"sfml|bgfx|filament|diligent|wgpu|vello|skia|imgui|"
                         r"dearpygui|pyglet|pygame|arcade|panda3d|ursina|nuklear|"
                         r"stellarium|kstars|celestia|openspace"),
    ("science-space", r"nasa|fprime|cfs\b|astrobee|trick\b|poliastro|skyfield|astropy|"
                      r"jwst|gpredict|gr-satellites|gnuradio|gqrx|sdr\+\+|openwebrx|"
                      r"rtl_433|multimon|direwolf|srsran|open5gs|free5gc|ueransim|"
                      r"kamailio|opensips|pjsip|baresip|jitsi-videobridge|mediasoup|"
                      r"pion|livekit|janus|ovenmedia|srs\b|nginx-rtmp|obs-studio|"
                      r"obs-websocket|restic|borg|kopia|rclone|duplicati|velero|"
                      r"rsnapshot|backrest|signal|libsignal|session|tutanota|"
                      r"proton|orbot|mullvad|cloudflared|boringtun|tailscale|frp\b|"
                      r"rathole|chisel|bore\b|localtunnel|workers-sdk"),
    ("data-infra", r"dbeaver|beekeeper|dbgate|adminer|phpmyadmin|pgadmin|sqlpad|"
                   r"chartdb|drawdb|bruno|hoppscotch|httpie|curl|gitea|gitlab|"
                   r"gogs|onedev|cli/cli|act\b|github-readme|renovate|dependabot|"
                   r"release-please|semantic-release|changesets|commitlint|husky|"
                   r"lint-staged|pre-commit|lefthook|git-cliff|gitoxide|^git\b|"
                   r"libgit2|go-git|isomorphic-git|jujutsu|sapling|git-lfs|"
                   r"git-filter-repo|tig\b|magit|github-desktop|gitbutler|opengrok|"
                   r"zoekt|livegrep|hound|reviewdog|danger|probot|actions-|gitpod|"
                   r"coder|code-server|openvscode|devpod|devcontainers|vscode|"
                   r"theia|zed|helix|neovim|vim\b|kakoune|lapce|micro\b|weblate|"
                   r"tolgee|pontoon|fluent|formatjs|i18next|lingui|ngx-translate|"
                   r"icu\b|cldr|docusaurus|mkdocs|sphinx|docsify|vitepress|"
                   r"starlight|nextra|mdbook|read-the-docs|readthedocs|myst|"
                   r"asciidoctor|pandoc|typst|tectonic|overleaf|latex|mathjax|"
                   r"katex|nvda|readability|axe-core|pa11y|lighthouse|webpagetest|"
                   r"sitespeed|squoosh|imagemin|sharp|libvips|imagemagick|pillow|svgo"),
    ("agents", r"pocketflow|archon|claude-code|goose|cline|roo-code|continue|aider|"
               r"bolt\.new|open-interpreter|ai-scientist|shinkaevolve|openevolve|"
               r"godel|textgrad|adalflow|mirascope|pydanticai|marvin|controlflow|"
               r"magentic|any-llm|any-agent|strands|agent-squad|mcp\b|"
               r"amazon-bedrock|agentcore|magentic-ui|taskweaver|ufo\b|promptflow|"
               r"semantic-kernel|omniparser|llmlingua|phicookbook|prompty|"
               r"foundry-local|rd-agent|sammo|trace\b|deepspeedexamples|jarvis|"
               r"taskmatrix|red-teaming|google-research"),
    ("model-stack", r"bert|t5x|^t5\b|vision_transformer|scenic|paxml|praxis|"
                    r"ml_collections|seqio|tensorstore|grain|jaxopt|trax|jax-md|"
                    r"learned_optimization|big-bench|megatron|transformerengine|"
                    r"apex|cutlass|cuda|tensorrt|dynamo|warp|physicsnemo|"
                    r"generativeai|nemo|cuopt|spark-rapids|cudf|cuml|cugraph|"
                    r"deeplearningexamples|nv-ingest|isaac|stylegan|vila|codellama|"
                    r"lingua|concept-model|blt\b|coconut|audioseal|animateddrawings|"
                    r"dit\b|slowfast|pytorchvideo|mobilellm|flow_matching|fastmri|"
                    r"pearl|ui-tars|trae-agent|flowgram|monolith|seed-coder|nacos|"
                    r"higress|spring-ai|federatedscope|data-juicer|sentinel|arthas|"
                    r"canal|datax|fastjson|druid|webagent|modelscope|"
                    r"clearervoice|3d-speaker|facechain|tnn\b|weknora|mmkv|tdesign|"
                    r"puerts|mars\b|paddle|ernie|brpc|amis\b|mindspore|mindnlp|"
                    r"mindocr|mindyolo|mindone|pretrained-language|noah-research|"
                    r"vllm-ascend|oneflow|libai|megengine|mimo|yolov6|longcat|"
                    r"baichuan|internlm|xcomposer|mindsearch|huixiangdou|internevo|"
                    r"intern-s1|mmengine|mmcv|mmagic|mmrotate|mmaction|mmdeploy|"
                    r"mmyolo|mmdetection3d|mmtracking|llm-jp|aria\b|qwen-vl|cogvlm|"
                    r"glm-130b|chatglm|longbench|autowebglm|webglm|codegeex|"
                    r"swissarmy|lavis|blip|minigpt|mplug-owl|otter|lmms-eval|"
                    r"vlmevalkit|mmmu|mmbench|seed-bench|pope|video-mme|"
                    r"longvideobench|video-llava|smollm|video-chatgpt|sharegpt4v|"
                    r"llm-awq|smoothquant|gptq|autogptq|autoawq|bitsandbytes|"
                    r"exllama|llm-compressor|gpt-neox|lm-evaluation|sae\b|"
                    r"starcoder|bigcode|petals|xmtf|promptsource|stablelm|"
                    r"redpajama|openchatkit|alpaca|dolly|lit-llama|qlora"),
    ("geo-energy", r"opentripplanner|onebusaway|gtfs|gbfs|\br5\b|matsim|activitysim|"
                   r"urbansim|aequilibrae|motis|navitia|osmium|pyosmium|"
                   r"openstreetmap|\bid\b|osmnx|pgrouting|postgis|traccar|pypsa|"
                   r"pandapower|dss_python|calliope|oemof|powermodels|matpower|"
                   r"energyplus|openstudio|pvlib|\bsam\b|windpowerlib|atlite|"
                   r"genx|emoncms|openfast|floris|gridlab|powsybl|batteryml|"
                   r"everest|ocpp|steve|evcc|openwb"),
    ("languages", r"cpython|^ruby\b|php-src|^go\b|openjdk|kotlin|swift|dotnet|roslyn|"
                  r"scala3|ocaml|elixir|erlang|clojure|racket|lua\b|luajit|nim\b|"
                  r"crystal|^v\b|odin|gleam|roc\b|carbon|dart|flutter|typescript|"
                  r"quickjs|boa\b|^v8\b|webkit|chromium|graal|pypy|rustpython|"
                  r"jerryscript|wren|janet|purescript|elm\b|rescript|agda|idris|"
                  r"rocq|gcc|mruby|ecma262|wabt|binaryen|emscripten|assemblyscript|"
                  r"wasmer|wasmedge|extism|spin\b"),
]

SECTIONS: list[tuple[str, str]] = [
    ("AI/LLM knowledge indexes", r"^1:|^4:|^7:|^8:|^16:|^99:"),
]


def classify(label: str, number: int) -> str:
    low = label.lower()
    for category, pattern in CATEGORY_RULES:
        if re.search(pattern, low):
            return category
    return "uncategorised"


def parse(src: Path) -> list[dict]:
    if not src.is_file():
        raise SystemExit(f"canonical list missing: {src}")
    rows: list[dict] = []
    line_re = re.compile(r"^\s*(\d+)\.\s+(.+?):\s+https://github\.com/([^/\s]+)/([^/\s#?]+)\s*$")
    for raw in src.read_text(encoding="utf-8").splitlines():
        if not raw.strip():
            continue
        m = line_re.match(raw)
        if not m:
            raise SystemExit(f"unparsable canonical line: {raw!r}")
        number = int(m.group(1))
        label = m.group(2).strip()
        owner = m.group(3)
        repo = m.group(4).strip()
        if repo.endswith(".git"):
            repo = repo[:-4]
        rows.append(
            {
                "number": number,
                "label": label,
                "display_name": label.split(" (")[0].strip(),
                "url": f"https://github.com/{owner}/{repo}",
                "owner": owner,
                "repo": repo,
                "slug": f"{owner}__{repo}".lower(),
            }
        )
    return rows


def main() -> int:
    rows = parse(SRC)
    if len(rows) != 911:
        raise SystemExit(f"expected 911 entries, parsed {len(rows)}")
    numbers = [r["number"] for r in rows]
    if numbers != list(range(1, 912)):
        missing = sorted(set(range(1, 912)) - set(numbers))
        raise SystemExit(f"numbering gap; missing={missing[:20]}")

    # --- verified upstream corrections (same repo moved/renamed) -------------
    corrections_path = OUT_DIR / "CORRECTIONS.json"
    corrections: dict = {}
    if corrections_path.is_file():
        corrections = json.loads(corrections_path.read_text(encoding="utf-8"))

    for r in rows:
        r["category"] = classify(r["label"], r["number"])
        r["verify_flag"] = VERIFY_FLAGS.get(r["number"], "")
        r["original_url"] = r["url"]
        r["correction"] = ""
        r["upstream_gone"] = ""
        fix = (corrections.get("corrections") or {}).get(str(r["number"]))
        if fix:
            r.update({
                "url": fix["url"],
                "owner": fix["owner"],
                "repo": fix["repo"],
                "slug": f"{fix['owner']}__{fix['repo']}".lower(),
                "correction": fix.get("reason", "verified move"),
            })
        gone = (corrections.get("upstream_gone") or {}).get(str(r["number"]))
        if gone:
            r["upstream_gone"] = gone
        r["clone_dir"] = f"F:/OKTIMAS_REPOS/{r['slug']}"
        r["adapter_module"] = ""  # filled by audit (actual file may differ in slug)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(rows, indent=1), encoding="utf-8")

    dist = Counter(r["category"] for r in rows)
    print(f"wrote {OUT}  ({len(rows)} entries)")
    print("category distribution:")
    for cat, n in dist.most_common():
        print(f"  {cat:20} {n}")
    print(f"verify-flagged: {sum(1 for r in rows if r['verify_flag'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
