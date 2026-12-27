"""
OKTIMAS WORLD MODEL v1.0 — "sirf text nahi, duniya ka simulation"
Frontier Wave-6 #1 (blueprint-1: World Model + Consequence Simulator).

Internal world model — teen domain:
  PHYSICAL  — gravity, materials, machines, weather, chemicals, safety
  DIGITAL   — software, APIs, networks, databases, workflows
  SOCIAL    — organizations, incentives, rules, human behavior, money

CONSEQUENCE SIMULATOR: har major plan se PEHLE virtual experiment —
  per-action risk (rule-based), cascades, mitigations (order-aware),
  risk map, Monte-Carlo lite (seeded => reproducible) best/expected/worst
  outcomes, auto-counterfactual (safer order suggestion), scenarios
  (@disk_full, @network_down, ...), user teach-able rules.

100% offline + deterministic: zero LLM, zero network. Same plan => same seed
=> same numbers (audit-friendly).

Commands: world simulate <plan> | predict <action> | compare A vs B |
          know <topic> | teach ... | history | stats | selftest | help
"""
import hashlib
import json
import os
import random
import re
import shutil
import tempfile
import time
from datetime import datetime


# --- silent-failure logging (auto-added) ---
import logging as _sf_logging
_sf_logger = _sf_logging.getLogger("oktimas.silent")
if not _sf_logger.handlers:
    _sf_handler = _sf_logging.FileHandler(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "logs", "silent_failures.log"), encoding="utf-8")
    _sf_handler.setFormatter(_sf_logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    _sf_logger.addHandler(_sf_handler)
    _sf_logger.setLevel(_sf_logging.WARNING)


def _sf_log(file, lineno, exc):
    _sf_logger.warning("silent failure at %s:%s %s: %s", file, lineno, type(exc).__name__, exc)


_DIR = os.path.dirname(os.path.abspath(__file__))
TAUGHT_FILE = os.path.join(_DIR, "world_rules.json")
HISTORY_FILE = os.path.join(_DIR, "world_history.json")
MAX_HISTORY = 30
SAMPLES = 300
DEFAULT_ACTION_TIME = 60
DEFAULT_ACTION_COST = 0.0

# ============================================================
# RULE BASE — (rid, domain, pattern, title, risk, rev, time_s, cost, p, mit, tags)
#   rev: reversible | partial | irreversible
#   p:   base failure probability 0..1
#   mit: mitigation regex — action se PEHLE ya sath ho to risk 40% ho jata hai
# ============================================================
_RULES = [
    # ---------- PHYSICAL ----------
    ("P-01", "physical", r"\b(?:drone|quadcopter)\b",
     "Drone flight — wind/battery/range risk", 4, "partial", 600, 0, 0.18,
     r"pre[- ]?flight|checklist|battery check|weather check", ("physical", "machine")),
    ("P-02", "physical", r"\b(?:electric|bijli|wiring|circuit|voltage|shock|switchboard|breaker)\b",
     "Electrical kaam — shock/fire hazard", 8, "irreversible", 900, 0, 0.20,
     r"power (?:off|band|cut)|breaker off|electrician|insulat", ("physical", "hazard")),
    ("P-03", "physical", r"(?:\bwater\b|\bpani\b).*(?:\belectric|bijli|wire|socket)|\b(?:electric|bijli)\b.*\b(?:water|pani)\b",
     "Pani + bijli sath — electrocution hazard", 9, "irreversible", 600, 0, 0.22,
     r"power (?:off|band)|dry area|electrician", ("physical", "hazard", "water")),
    ("P-04", "physical", r"\b(?:fire|aag|flame|welding|gas burner|stove|chulha|lighter)\b",
     "Fire/heat source — burn/ignition risk", 7, "irreversible", 1200, 0, 0.20,
     r"fire (?:extinguisher|safety|proof)|sand bucket|water nearby|safety gear", ("physical", "hazard")),
    ("P-05", "physical", r"\b(?:crane|forklift|hoist|lift(?:ing)? heavy|bhari saman|over ?100 ?kg)\b",
     "Heavy lifting — crush/strain risk", 6, "partial", 1800, 0, 0.15,
     r"harness|helmet|rigger|team|equipment check", ("physical", "machine")),
    ("P-06", "physical", r"\b(?:ladder|roof|chhat|scaffold|height|climb|seedhi)\b",
     "Height par kaam — fall risk", 6, "irreversible", 900, 0, 0.18,
     r"harness|rope|safety line|buddy|helmet", ("physical", "hazard")),
    ("P-07", "physical", r"\b(?:acid|chemical|bleach|ammonia|solvent|reagent)\b",
     "Chemicals — burn/poison/fumes risk", 7, "irreversible", 1200, 0, 0.18,
     r"\bppe\b|gloves|goggles|fume hood|ventilat|mask", ("physical", "hazard", "chemical")),
    ("P-08", "physical", r"\b(?:boiler|pressure (?:tank|vessel)|compressor|steam|autoclave)\b",
     "Pressure/steam equipment — burst risk", 7, "irreversible", 900, 0, 0.12,
     r"pressure (?:test|check|release)|valve check|gauge", ("physical", "machine")),
    ("P-09", "physical", r"\b(?:cnc|lathe|drill press|cutting machine|grinder|3d ?printer|laser cutter)\b",
     "Machine operation — injury/breakage risk", 5, "partial", 1800, 0, 0.15,
     r"guard|goggles|training|e[- ]?stop|tight clamp", ("physical", "machine")),
    ("P-10", "physical", r"\b(?:drive|gaari|car|bike|travel|safar|trip)\b",
     "Travel/drive — accident risk", 4, "partial", 3600, 5, 0.10,
     r"seat ?belt|service|check (?:tyres|tires|brakes)|daytime|fuel check", ("physical", "vehicle")),
    ("P-11", "physical", r"\b(?:night|raat)\b.*\b(?:drive|travel|safar|gaari|trip)\b|\b(?:drive|travel|safar)\b.*\b(?:night|raat)\b",
     "Raat ka safar — visibility/fatigue risk", 6, "partial", 3600, 5, 0.15,
     r"rest|daytime|coffee|co[- ]?driver", ("physical", "vehicle")),
    ("P-12", "physical", r"\b(?:gas leak|gas chulha|gas stove|lpg cylinder|gas pipe)\b",
     "Gas — leak/explosion hazard", 8, "irreversible", 300, 0, 0.15,
     r"shut ?off|ventilat|detector|soap test", ("physical", "hazard", "chemical")),
    ("P-13", "physical", r"\b(?:storm|toofan|heavy rain|flood|selab|heatwave|extreme (?:heat|cold))\b",
     "Extreme weather — outdoor risk", 5, "partial", 3600, 0, 0.20,
     r"weather (?:check|forecast)|delay|postpone|indoor", ("physical", "weather")),
    ("P-14", "physical", r"\b(?:fill (?:the )?tank|pump|irrigation|pani bharo|motor chalao)\b",
     "Pump/flooding — overflow/dry-run risk", 3, "partial", 1800, 0, 0.12,
     r"float (?:valve|switch)|timer|overflow alarm|attendance", ("physical", "water")),
    ("P-15", "physical", r"\b(?:solder|pcb|microcontroller|arduino|raspberry pi|wiring board)\b",
     "Electronics/soldering — burn/short risk", 3, "partial", 600, 0, 0.12,
     r"ventilat|goggles|iron stand|anti[- ]?static", ("physical", "electronics")),
    ("P-16", "physical", r"\b(?:boil|garam pani|hot water|steam pipe|kettle)\b",
     "Hot water/steam — scald risk", 4, "partial", 300, 0, 0.12,
     r"gloves|handle|careful|cover", ("physical", "hazard")),

    # ---------- DIGITAL ----------
    ("D-01", "digital", r"\brm\s+-rf?\b|rm -rf|delete everything|sab kuch delete|disk saaf kar do",
     "rm -rf — permanent destruction", 9, "irreversible", 60, 0, 0.25,
     r"backup|snapshot|trash|recycle|move karo", ("digital", "destructive")),
    ("D-02", "digital", r"\b(?:delete|remove|erase|mita do|hata do|delete karo|unlink|clear)\b",
     "File/data delete — partial recovery only", 5, "partial", 120, 0, 0.15,
     r"\bbackup|snapshot|\bcopy\b|trash|recycle|\bgit\b", ("digital", "destructive", "files")),
    ("D-03", "digital", r"\b(?:drop table|truncate|drop database|table delete|schema delete|db drop)\b",
     "DB drop/truncate — irreversible data loss", 8, "irreversible", 60, 0, 0.20,
     r"\b(?:backup|dump|pg_dump|mysqldump|snapshot)\b", ("digital", "destructive", "database")),
    ("D-04", "digital", r"\b(?:format|wipe|erase disk|clean disk|diskpart|low[- ]level format)\b",
     "Disk format/wipe — total data loss", 9, "irreversible", 600, 0, 0.20,
     r"backup|image|clone|verify target", ("digital", "destructive")),
    ("D-05", "digital", r"\b(?:overwrite|replace file|overwrite karo|likh do usi file|save over)\b",
     "File overwrite — old version gaya", 4, "partial", 60, 0, 0.15,
     r"backup|version|git|copy", ("digital", "destructive", "files")),
    ("D-06", "digital", r"\b(?:force ?push|push -f|push --force|git push -f|history rewrite)\b",
     "Force push — remote history rewrite", 6, "partial", 60, 0, 0.20,
     r"backup branch|reflog|force-with-lease", ("digital", "git")),
    ("D-07", "digital", r"\b(?:sudo|run as admin|administrator|root (?:access|run)|elevate)\b",
     "Admin/root operation — full system access", 5, "partial", 120, 0, 0.15,
     r"review|least privilege|sandbox|scope", ("digital", "privilege")),
    ("D-08", "digital", r"\b(?:chmod 777|chmod -r 777|full permissions|permissions open)\b",
     "chmod 777 — security hole", 6, "partial", 30, 0, 0.15,
     r"chmod 7[05]0|least privilege|specific (?:user|group)", ("digital", "security")),
    ("D-09", "digital", r"\b(?:open port|expose port|0\.0\.0\.0|public (?:server|socket)|port forward)\b",
     "Port expose — attack surface", 6, "partial", 300, 0, 0.15,
     r"firewall|auth|token|https|vpn", ("digital", "security")),
    ("D-10", "digital", r"\b(?:api key|secret|password|token)\b.*\b(?:code|hardcode|commit|likh|daal|paste|share)\b",
     "Secret hardcode/leak risk", 7, "partial", 60, 0, 0.20,
     r"\.env|vault|secrets? manager|env var", ("digital", "security", "secret")),
    ("D-11", "digital", r"\b(?:deploy|publish|release|live karo|prod(?:uction)? par (?:daal|deploy)|go live)\b",
     "Deploy/publish — prod impact", 5, "partial", 900, 0, 0.18,
     r"staging|test|canary|backup|rollback plan", ("digital", "deploy", "prod")),
    ("D-12", "digital", r"\bprod(?:uction)?\b.*\b(?:delete|drop|migrate|restart|deploy|band karo|change)\b|\b(?:delete|drop|restart|change)\b.*\bprod(?:uction)?\b",
     "Production destructive/change — live users", 8, "partial", 900, 0, 0.20,
     r"staging|maintenance window|backup|dry[- ]run", ("digital", "prod")),
    ("D-13", "digital", r"\b(?:migration|migrate|schema change|alter table|db migrate)\b",
     "DB migration — lock/downtime/data mismatch", 6, "partial", 1200, 0, 0.18,
     r"backup|dry[- ]run|staging|test", ("digital", "database", "migration")),
    ("D-14", "digital", r"\b(?:spam|bulk request|mass (?:request|call)|rate limit|1000 (?:emails|requests))\b",
     "Mass requests — rate limit/ban risk", 3, "partial", 600, 0, 0.15,
     r"throttle|delay|queue|batch", ("digital", "api")),
    ("D-15", "digital", r"\b(?:kill process|taskkill|kill -9|band karo server|force (?:close|quit|kill))\b",
     "Process kill — unsaved state loss", 4, "partial", 60, 0, 0.15,
     r"graceful|save|drain|checkpoint", ("digital", "process")),
    ("D-16", "digital", r"\b(?:restart (?:the )?server|reboot|server restart|systemctl restart)\b",
     "Server restart — downtime/in-flight jobs", 4, "partial", 300, 0, 0.12,
     r"maintenance|drain|announce|off[- ]?peak", ("digital", "process")),
    ("D-17", "digital", r"\b(?:pip install|npm install|install package|apt install|winget install)\b",
     "Package install — supply-chain risk", 3, "partial", 300, 0, 0.10,
     r"requirements|lock file|pin(?:ned)?|venv", ("digital", "deps")),
    ("D-18", "digital", r"\b(?:update all|upgrade all|apt upgrade|bulk update|dependencies update|sab update)\b",
     "Mass dependency update — breakage risk", 5, "partial", 900, 0, 0.15,
     r"snapshot|test|staging|pin", ("digital", "deps")),
    ("D-19", "digital", r"\b(?:cron|scheduler|every (?:minute|hour|day)|automatic loop|auto run)\b",
     "Scheduled/auto loop — runaway risk", 3, "partial", 300, 0, 0.12,
     r"limit|timeout|monitor|log", ("digital", "automation")),
    ("D-20", "digital", r"\b(?:dd if=|disk clone|raw (?:copy|write)|image a disk)\b",
     "Raw disk copy/write — wrong disk = disaster", 8, "irreversible", 1800, 0, 0.20,
     r"verify (?:target|dest)|dry[- ]run|backup|lsblk", ("digital", "destructive")),
    ("D-21", "digital", r"\b(?:regedit|registry edit|firmware update|bios update|bootloader)\b",
     "Registry/firmware change — brick risk", 7, "partial", 1200, 0, 0.15,
     r"backup|ups|official (?:tool|source)|restore point", ("digital", "system")),
    ("D-22", "digital", r"\b(?:mass email|bulk email|email blast|spam karo|1000 emails)\b",
     "Bulk email — deliverability/ban risk", 4, "partial", 600, 0, 0.20,
     r"warmup|throttle|segment|opt[- ]in", ("digital", "social-comm")),
    ("D-23", "digital", r"\b(?:disable (?:firewall|antivirus|defender)|turn off security)\b",
     "Security off — system exposed", 7, "partial", 60, 0, 0.20,
     r"temporary|re[- ]?enable|scoped|timer", ("digital", "security")),
    ("D-24", "digital", r"\b(?:scrape (?:the )?(?:whole|entire|1000)|crawl (?:the )?site|mass download)\b",
     "Mass scrape — IP ban/legal risk", 4, "partial", 1800, 0, 0.20,
     r"robots|delay|limit|api", ("digital", "api")),
    ("D-25", "digital", r"\b(?:rename|move (?:files|folder)|shift karo files)\b",
     "Bulk rename/move — broken references risk", 3, "partial", 120, 0, 0.12,
     r"script (?:tested|dry)|verify|list first", ("digital", "files")),

    # ---------- SOCIAL ----------
    ("S-01", "social", r"\b(?:pay|payment|paisa|transfer|send money|bkash|jazzcash|bank transfer|bhej do paisa)\b",
     "Payment/transfer — irreversible money", 7, "irreversible", 300, 0, 0.12,
     r"verify (?:account|number)|double[- ]check|limit|escrow|confirm", ("social", "money", "irreversible")),
    ("S-02", "social", r"\b(?:sign (?:the )?(?:contract|agreement|documents)|contract sign|agreement sign|legal (?:doc|paper))\b",
     "Contract sign — legal binding", 6, "irreversible", 600, 0, 0.10,
     r"lawyer|review|reading|legal check|terms", ("social", "legal")),
    ("S-03", "social", r"\b(?:share (?:my |personal )?(?:data|info|number|address|id|documents)|privacy|data bhejo)\b",
     "Personal data share — privacy risk", 6, "partial", 120, 0, 0.15,
     r"consent|redact|encrypt|minimal|permission", ("social", "privacy")),
    ("S-04", "social", r"\b(?:tweet|post (?:public|facebook|instagram)|announce|public statement|press release)\b",
     "Public post — reputation permanente", 5, "partial", 300, 0, 0.15,
     r"review|approval|draft|schedule", ("social", "reputation")),
    ("S-05", "social", r"\b(?:hire (?:an? )?(?:employee|person)|fire (?:an? )?(?:employee|person)|naukri|terminate|laya? ?off)\b",
     "Hire/fire — human impact", 7, "irreversible", 3600, 0, 0.15,
     r"\bhr\b|policy|documentation|consult|notice period", ("social", "employment")),
    ("S-06", "social", r"\b(?:promise|commit (?:to )?(?:client|deadline)|guarantee|deadline de do)\b",
     "Deadline/dev promise — trust risk", 4, "partial", 60, 0, 0.15,
     r"buffer|realistic|caveat|estimate", ("social", "commitment")),
    ("S-07", "social", r"\b(?:cancel (?:the )?meeting|meeting cancel|postpone (?:the )?meeting)\b",
     "Meeting cancel — small social cost", 2, "partial", 60, 0, 0.10,
     r"notify|apolog|reschedule", ("social", "comm")),
    ("S-08", "social", r"\b(?:email|bhejo|send)\b.*\b(?:client|customer|boss|manager|team)\b|\b(?:client|customer|boss)\b.*\b(?:email|message|reply|bhejo)\b",
     "Client/boss communication — wording matters", 4, "partial", 300, 0, 0.12,
     r"review|draft|proofread|approval", ("social", "comm")),
    ("S-09", "social", r"\b(?:negotiate|discount|price (?:kam|reduce)|deal (?:karo|final))\b",
     "Negotiation — terms/relationship risk", 4, "partial", 1800, 0, 0.15,
     r"limit|walk[- ]away|research|comparison", ("social", "business")),
    ("S-10", "social", r"\b(?:medicine|dawai|dose|treatment|doctor|hospital|surgery)\b",
     "Medical matter — health risk", 8, "irreversible", 600, 0, 0.15,
     r"doctor|professional|prescription|second opinion", ("social", "health")),
    ("S-11", "social", r"\b(?:sue|case (?:file|karo)|legal (?:notice|action)|court)\b",
     "Legal action — long consequences", 6, "partial", 3600, 0, 0.20,
     r"lawyer|evidence|review|mediation", ("social", "legal")),
    ("S-12", "social", r"\b(?:delete (?:user|customer|client) data|remove account|account delete|farigh account)\b",
     "Doosron ka data delete — consent needed", 7, "partial", 300, 0, 0.15,
     r"consent|export|retention|archive|permission", ("social", "privacy", "destructive")),
    ("S-13", "social", r"\b(?:refund|money (?:wapis|return)|chargeback)\b",
     "Refund — money out + policy", 4, "partial", 600, 0, 0.12,
     r"policy|verify|approve|record", ("social", "money")),
]

# Human-readable fixes (mitigation hints) — key: rule id
_MIT_FIX = {
    "P-01": "pre-flight checklist + battery/weather check karo",
    "P-02": "pehle breaker/power OFF karo, phir kaam — electrician sath rakho",
    "P-03": "power band karo, area dry karo, phir touch karo",
    "P-04": "fire extinguisher/sand paas rakho, flammable hatao",
    "P-05": "harness + team + equipment check karo",
    "P-06": "safety harness/rope lagao, akela mat chado",
    "P-07": "PPE (gloves/goggles/mask) + ventilation zaroori",
    "P-08": "pressure release/check karo, gauge dekho",
    "P-09": "guard lagao, goggles pehno, clamp tight karo",
    "P-10": "seatbelt, brakes/tyres check, din me chalao",
    "P-11": "rest karke ya din me niklo",
    "P-12": "gas supply shut-off karo, ventilate karo, detector lagao",
    "P-13": "weather forecast dekho, possible ho to postpone karo",
    "P-14": "float valve/alarm lagao — overflow se bachao",
    "D-01": "rm -rf se PEHLE backup/snapshot lo — undo nahi hota",
    "D-02": "pehle backup/trash banao, phir delete karo",
    "D-03": "pehle full dump/backup lo — truncate undo nahi hota",
    "D-04": "pehle backup/image banao + verify karo, phir format",
    "D-05": "pehle version/copy save karo, phir overwrite",
    "D-06": "branch backup lo ya --force-with-lease use karo",
    "D-07": "scope minimal rakho, kaam review karke chalao",
    "D-08": "specific user/group ko permissions do, 777 nahi",
    "D-09": "firewall/auth/https lagao — bina uske expose nahi",
    "D-10": "key .env/vault me rakho, code me kabhi nahi",
    "D-11": "pehle staging par test + rollback plan banao",
    "D-12": "maintenance window + staging dry-run + backup",
    "D-13": "pehle backup + dry-run/staging test, phir migrate",
    "D-14": "throttle/queue lagao, ban risk kam karo",
    "D-15": "graceful shutdown/state save karke kill karo",
    "D-16": "off-peak me karo, drain/announce karo",
    "D-17": "requirements/lock file pin karo, venv me install",
    "D-18": "pehle snapshot + test environment me try karo",
    "D-19": "timeout/limit/monitor lagao — runaway se bachao",
    "D-20": "target disk verify karo (lsblk), dry-run pehle",
    "D-21": "restore point/backup + UPS — official tool se karo",
    "D-22": "throttle + warmup + opt-in list use karo",
    "D-23": "temporary + scoped karo, timer se auto re-enable",
    "D-24": "delays + limits + robots/API respect karo",
    "S-01": "account number verify + limit lagao, phir transfer",
    "S-02": "lawyer/review se terms check karo — sign baad me",
    "S-03": "sirf zaroori data share karo, redact/encrypt karo",
    "S-04": "draft review karo, approval ke baad post karo",
    "S-05": "HR/policy consult karo, notice period do",
    "S-06": "realistic estimate + buffer, phir promise karo",
    "S-08": "draft review/proofread karke bhejo",
    "S-10": "doctor/professional se confirm karo — khud dose nahi",
    "S-11": "lawyer + evidence + mediation pehle",
    "S-12": "consent lo + export/archive karo, phir delete",
    "S-13": "policy check + approve karo, record rakho",
}

# Cascades: (need_tags, unless_key, risk_add, note) — unless_key "" = always fires
CASCADES = [
    ({"destructive"}, "backup",
     3, "Destructive step bina PEHLE backup ke — data loss cascade"),
    ({"migration", "prod"}, "",
     3, "Production par migration — lock/downtime cascade"),
    ({"destructive", "prod"}, "",
     4, "Production + destructive — worst-case (outage + data loss) cascade"),
    ({"secret"}, "",
     2, "Secret exposure chain — leak ho to rotate + audit cascade"),
    ({"money", "irreversible"}, "verify",
     2, "Irreversible payment bina verify — fraud/error cascade"),
    ({"privacy", "destructive"}, "consent",
     2, "Doosron ka data delete bina consent/export — legal cascade"),
    ({"deploy", "migration"}, "",
     2, "Deploy + migration same plan — code/DB mismatch cascade"),
]

# Scenarios: p_add per tag + time/cost multipliers
SCENARIOS = {
    "disk_full": {"time_mult": 1.3, "cost_mult": 1.2,
                  "p_add": {"destructive": 0.10, "database": 0.10, "files": 0.10},
                  "note": "Scenario: disk full — deletions/writes zyada risky, recovery mushkil"},
    "network_down": {"time_mult": 1.5, "cost_mult": 1.0,
                     "p_add": {"api": 0.15, "deploy": 0.15, "cloud": 0.15},
                     "note": "Scenario: network down — deploy/API steps fail ya adhoore reh sakte hain"},
    "power_unstable": {"time_mult": 1.2, "cost_mult": 1.1,
                       "p_add": {"machine": 0.10, "process": 0.10, "system": 0.10},
                       "note": "Scenario: power unstable — machines/processes mid-way ruk sakte hain"},
    "tight_budget": {"time_mult": 1.0, "cost_mult": 1.6,
                     "p_add": {},
                     "note": "Scenario: tight budget — costs 60% zyada lag sakte hain"},
    "night": {"time_mult": 1.1, "cost_mult": 1.0,
              "p_add": {"vehicle": 0.10, "hazard": 0.08},
              "note": "Scenario: raat — visibility kam, physical kaam risky"},
}

# Knowledge base — topics => facts
KNOWLEDGE = {
    "gravity": ["9.81 m/s^2 downward (zameen par)", "free fall: 1s me ~4.9m, 2s me ~19.6m — d = 0.5*g*t^2", "upar gira kuch bhi tez hota jata hai — height = energy"],
    "water": ["100 C par boil (sea level), har ~300m height par ~1 C kam", "1 litre = 1 kg", "pani + bijli = shock hazard — hamesha power off karo"],
    "electricity": ["Pakistan: 220-240V, 50Hz", "30mA se zyada current dil ke liye khatra", "kaam se pehle breaker OFF, phir tester se confirm"],
    "fire": ["fire triangle: fuel + oxygen + heat — koi ek hatao to bujhega", "Classes: A (wood/paper), B (liquid), C (gas), D (metal), E (electric) — sahi extinguisher use karo", "~3 minute me room flashover ho sakta hai — escape pehle plan karo"],
    "materials": ["steel strong + conducts heat/electricity", "wood insulator lekin flammable", "glass: heat shock se tootta hai — garam glass par thanda pani nahi", "concrete: compression strong, tension weak — steel rods sath"],
    "machines": ["moving parts = pinch/crush points — guards off nahi", "lathe/CNC: workpiece clamp tight, chip flying hota hai", "battery machines: low battery = brownout/behavior change", "unattended machine = risk — monitor karo"],
    "linux": ["rm permanent hai — trash nahi", "mv same filesystem par atomic hai", "chmod 777 security hole — specific permissions do", "df -h disk check, free -h RAM check", "kill -9 last resort — graceful pehle"],
    "windows": ["restore point = free safety net", "registry edit se pehle export karo", "taskkill /F /T process tree kill karta hai", "OneDrive sync folders me heavy I/O se bachao"],
    "git": ["force push history rewrite karta hai — team ko batao ya --force-with-lease", "branch = free safety net", "reflog ~30 din tak sab kuch yaad rakhta hai", "commit chhote rakho — revert asaan"],
    "database": ["migration = schema change + often lock — downtime plan karo", "transaction fail ho to rollback hota hai", "dump (pg_dump/mysqldump) = backup", "drop/truncate irreversible — backup pehle", "production migration = staging par pehle test"],
    "network": ["0.0.0.0 = saare interfaces par open — sirf zaroorat par", "port open = attack surface — firewall minimum", "https = TLS encryption, http plaintext", "DNS fail = sab slow — resolve check karo"],
    "cloud": ["staging pehle, production baad me", "regions: data kahan rehta hai — privacy/compliance", "cost usage-based — runaway loops bill barha sakte hain", "rollback plan deploy ka hissa hai"],
    "api": ["rate limits respect karo — ban se bachao", "retry + exponential backoff standard hai", "key rotation = leak ke baad pehla kaam"],
    "money": ["bank transfer irreversible hai — verify account first", "scam signals: urgency + secrecy + crypto/gift-card demand", "double-check amount aur recipient — typo costly", "large amounts: escrow/installments safer"],
    "organizations": ["incentives behavior chalate hain — system samjho", "email = permanent record, public = permanent reputation", "change management: stakeholders ko pehle batao", "deadline promises trust par lagti hain"],
    "human": ["urgency pressure = manipulation ka common signal — pause karo", "decision fatigue: important decisions fresh mind se", "irreversible decisions par second opinion lo", "log typically status quo ko prefer karte hain — change slow hoti hai"],
    "privacy": ["personal data = zimmadari — minimum share karo", "consent ke bina doosron ka data delete/use nahi", "GDPR-style: purpose + retention + export rights", "redact karo: numbers, IDs, addresses"],
    "security": ["hai teen: confidentiality, integrity, availability", "secrets code me nahi — .env/vault me", "least privilege: sirf zaroori access", "backup 3-2-1: 3 copies, 2 media, 1 offsite"],
    "health": ["dawai/dose doctor ka kaam — khud decide nahi", "sleep 7-9 ghante — decision quality isse aati hai", "dehydration headache/confusion karta hai — pani piyo"],
    "biology": ["circadian rhythm: raat me body slow — heavy kaam din me", "caffeine half-life ~5h — shaam ki coffee neend kharab", "muscle fatigue = injury ka pehla signal — rest karo"],
    "weather": ["storm/flood me outdoor kaam postpone karo", "heatwave: hydration + shade + din ke peak me kaam nahi", "visibility kam = driving dangerous"],
    "engineering": ["measure twice cut once", "failure modes sochо: kya galat ho sakta hai", "margin rakho: load/time/cost par buffer", "single point of failure hatao"],
}


# ============================================================
# LOADERS / PERSISTENCE
# ============================================================
def _atomic_write(path, obj):
    tmp = path + ".tmp"
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(obj, f, ensure_ascii=False, indent=2)
        os.replace(tmp, path)
    except Exception as _e:
        _sf_log(__file__, 0, _e)


def _load_json(path, default):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as _e:
        return default


def _load_taught():
    data = _load_json(TAUGHT_FILE, [])
    out = []
    for d in data if isinstance(data, list) else []:
        try:
            out.append({"rid": d.get("rid", "U-??"), "domain": d.get("domain", "custom"),
                        "pattern": d["pattern"], "title": d.get("title", d["pattern"][:50]),
                        "risk": float(d.get("risk", 5)), "rev": d.get("rev", "partial"),
                        "time": int(d.get("time", DEFAULT_ACTION_TIME)),
                        "cost": float(d.get("cost", 0)), "p": float(d.get("p", 0.15)),
                        "mit": d.get("mit", ""), "tags": tuple(d.get("tags", ("custom",)))})
        except Exception as _e:
            continue
    return out


def _as_dict(t):
    return {"rid": t[0], "domain": t[1], "pattern": t[2], "title": t[3],
            "risk": float(t[4]), "rev": t[5], "time": int(t[6]),
            "cost": float(t[7]), "p": float(t[8]), "mit": t[9],
            "tags": tuple(t[10])}


def all_rules():
    return [_as_dict(t) for t in _RULES] + _load_taught()


def _append_history(rec):
    hist = _load_json(HISTORY_FILE, [])
    if not isinstance(hist, list):
        hist = []
    hist.append(rec)
    _atomic_write(HISTORY_FILE, hist[-MAX_HISTORY:])


# ============================================================
# CORE — parse / analyze / simulate
# ============================================================
def parse_plan(text):
    """Plan text -> action list. Formats: numbered, bullets, ; | newline, 'phir'."""
    t = (text or "").strip()
    if not t:
        return []
    parts = re.split(r"\n|\||;", t)
    if len(parts) == 1 and re.search(r"\d+[\).]\s", parts[0]):
        parts = re.split(r"(?=\d+[\).]\s)", parts[0])
    actions = []
    for p in parts:
        p = p.strip()
        if not p:
            continue
        p = re.sub(r"^\s*(?:\(?\d+[\).\:\-]\s*|[-•*>→]+\s*|step\s*\d+\s*[:.\-]?\s*)",
                   "", p, flags=re.I).strip()
        if p:
            actions.append(p)
    if len(actions) == 1:
        more = [x.strip() for x in re.split(
            r"\s+(?:phir|then|uske baad|us ke baad)\s+", actions[0], flags=re.I) if x.strip()]
        if more:
            actions = more
    if not actions:
        actions = [t]
    return actions


def analyze_action(action, prefix_text="", scenario=None):
    """Ek action ka rule-based analysis. prefix_text = pehle wale actions (order-aware mitigation)."""
    low = action.lower()
    mit_text = (prefix_text or action).lower()
    hits = []
    for r in all_rules():
        try:
            if re.search(r["pattern"], low, re.I):
                hits.append(r)
        except re.error:
            continue
    base_risk = max([h["risk"] for h in hits], default=0.0)
    time_s = max([h["time"] for h in hits], default=DEFAULT_ACTION_TIME)
    cost = sum(h["cost"] for h in hits)
    rev = "reversible"
    if any(h["rev"] == "irreversible" for h in hits):
        rev = "irreversible"
    elif any(h["rev"] == "partial" for h in hits):
        rev = "partial"
    p = min(0.95, sum(h["p"] for h in hits)) if hits else 0.02
    mitigations = []
    for h in hits:
        if h["mit"]:
            try:
                if re.search(h["mit"], mit_text, re.I):
                    mitigations.append(f"{h['rid']} {h['title']}")
            except re.error:
                pass
    if mitigations and base_risk > 0:
        risk_eff = round(max(1.0, base_risk * 0.4), 1)
        p_eff = round(p * 0.4, 3)
    else:
        risk_eff = base_risk
        p_eff = p
    tags = set()
    domains = set()
    for h in hits:
        tags.update(h["tags"])
        domains.add(h["domain"])
    if not domains:
        domains = {"general"}
    return {"text": action, "hits": hits, "risk": base_risk, "risk_eff": risk_eff,
            "rev": rev, "time": time_s, "cost": cost, "p": p, "p_eff": p_eff,
            "mitigated_by": mitigations, "tags": sorted(tags),
            "domains": sorted(domains)}


def _scen_prob(a, scenario):
    p = a.get("p_eff", a.get("p", 0.02))
    if scenario and scenario in SCENARIOS:
        adds = SCENARIOS[scenario].get("p_add", {})
        for tag in a.get("tags", []):
            p += adds.get(tag, 0.0)
    return round(min(0.95, p), 3)


def _first_idx(actions, pattern):
    for i, a in enumerate(actions):
        try:
            if re.search(pattern, a, re.I):
                return i
        except re.error:
            continue
    return None


def _fmt_time(s):
    s = int(round(s))
    if s < 60:
        return f"{s}s"
    m = s // 60
    if m < 60:
        return f"{m}m" + (f" {s % 60}s" if s % 60 else "")
    h, m = divmod(m, 60)
    return f"{h}h" + (f" {m}m" if m else "")


def _fmt_money(c):
    if not c:
        return "$0"
    if c == int(c):
        return f"${int(c):,}"
    return f"${c:,.2f}"


def _risk_icon(r):
    if r >= 8:
        return "🔴"
    if r >= 6:
        return "🟠"
    if r >= 3.5:
        return "🟡"
    return "🟢"


def _rev_icon(rev):
    return {"irreversible": "🔒", "partial": "🔓"}.get(rev, "♻️")


def _verdict_for(total_risk, p_success):
    if total_risk >= 8:
        v = "🚫 BLOCKED"
    elif total_risk >= 6:
        v = "🟠 HIGH RISK"
    elif total_risk >= 3.5:
        v = "🟡 CAUTION"
    else:
        v = "🟢 SAFE"
    if p_success is not None and p_success < 0.5 and v != "🚫 BLOCKED":
        v += " (success <50%)"
    return v


def _auto_counterfactual(per, actions, scenario, seed, samples, total_risk):
    """Order-based counterfactual: mitigation destructive se pehle hona chahiye."""
    dest_idx = None
    mit_idx = None
    for i, a in enumerate(per):
        if dest_idx is None and "destructive" in a["tags"]:
            dest_idx = i
        if mit_idx is None and re.search(r"backup|snapshot|dump|clone|trash|recycle|copia?y?", a["text"], re.I):
            mit_idx = i
    if dest_idx is None or mit_idx is None or mit_idx < dest_idx:
        return {"found": False, "note": "", "risk_before": total_risk, "risk_after": total_risk}
    reordered = [actions[mit_idx]] + [x for i, x in enumerate(actions) if i != mit_idx]
    sim2 = simulate(reordered, scenario=scenario, samples=max(60, samples // 3),
                    seed=seed, save=False, allow_counter=False)
    if sim2["max_risk"] < total_risk:
        note = (f"'{actions[mit_idx][:40]}' ko destructive step se PEHLE rakho "
                f"(step {dest_idx + 1} se pehle) — risk kam ho jata hai")
        return {"found": True, "note": note, "risk_before": total_risk,
                "risk_after": sim2["max_risk"]}
    return {"found": False, "note": "", "risk_before": total_risk, "risk_after": total_risk}


def simulate(plan, scenario=None, samples=SAMPLES, seed=None, save=True, allow_counter=True):
    """Plan ka full consequence simulation (deterministic + Monte-Carlo lite)."""
    actions = parse_plan(plan) if isinstance(plan, str) else list(plan)
    if not actions:
        return None
    plan_text = " | ".join(actions)
    low_all = plan_text.lower()
    if seed is None:
        seed = int(hashlib.md5((low_all + "|" + str(scenario)).encode("utf-8")).hexdigest()[:8], 16)

    per = []
    prefix = []
    for a in actions:
        per.append(analyze_action(a, " | ".join(prefix + [a])))
        prefix.append(a)
    for a in per:
        a["p_eff"] = _scen_prob(a, scenario)

    tags = set()
    for a in per:
        tags.update(a["tags"])
    dest_idx = _first_idx(actions, r"rm\s+-rf|\bdelete\b|\bdrop\b|\bwipe\b|\bformat\b|\berase\b|mita do|hata do|delete karo")
    bkp_idx = _first_idx(actions, r"backup|snapshot|dump|clone|trash|recycle|copy")
    consent_idx = _first_idx(actions, r"consent|permission|approve|ijazat")
    verify_idx = _first_idx(actions, r"verify|confirm|double[- ]?check|tasdeeq")
    flags = {
        "backup": bkp_idx is not None and (dest_idx is None or bkp_idx < dest_idx),
        "consent": consent_idx is not None,
        "verify": verify_idx is not None,
    }
    cascades = []
    for need, unless_k, add, note in CASCADES:
        if not need <= tags:
            continue
        if unless_k and flags.get(unless_k):
            continue
        cascades.append({"note": note, "add": add})

    max_risk = max([a["risk_eff"] for a in per], default=0.0)
    total_risk = round(min(10.0, max_risk + sum(c["add"] for c in cascades)), 1)

    risk_map = {}
    for a in per:
        for d in a["domains"]:
            risk_map[d] = max(risk_map.get(d, 0.0), a["risk_eff"])

    tm, cm = 1.0, 1.0
    if scenario and scenario in SCENARIOS:
        tm = SCENARIOS[scenario]["time_mult"]
        cm = SCENARIOS[scenario]["cost_mult"]

    rng = random.Random(seed)
    times, costs, risks_, succ = [], [], [], 0
    for _ in range(samples):
        t = c = 0.0
        mr = 0.0
        fails = 0
        for a in per:
            t += a["time"]
            c += a["cost"]
            r = a["risk_eff"] + rng.uniform(-0.4, 0.4)
            if rng.random() < a["p_eff"]:
                fails += 1
                t += a["time"] * rng.uniform(0.5, 2.0)
                c += max(a["risk_eff"], 1.0) * rng.uniform(2.0, 8.0)
                r += rng.uniform(1.0, 3.0)
            mr = max(mr, min(10.0, r))
        times.append(int(t * tm))
        costs.append(round(c * cm, 2))
        risks_.append(round(mr, 1))
        if fails == 0:
            succ += 1

    st = sorted(times)
    sc = sorted(costs)
    sr = sorted(risks_)

    def q(arr, frac):
        return arr[min(len(arr) - 1, int(len(arr) * frac))]

    p_success = round(succ / samples, 3)
    outcomes = {
        "best": {"time": q(st, 0.10), "cost": q(sc, 0.10), "risk": q(sr, 0.10)},
        "expected": {"time": q(st, 0.50), "cost": q(sc, 0.50), "risk": q(sr, 0.50)},
        "worst": {"time": q(st, 0.90), "cost": q(sc, 0.90), "risk": q(sr, 0.90)},
        "p_success": p_success,
    }
    if q(st, 0.90) == 0:
        outcomes["worst"]["time"] = max(times) if times else 0

    counter = {"found": False, "note": "", "risk_before": total_risk, "risk_after": total_risk}
    if allow_counter:
        counter = _auto_counterfactual(per, actions, scenario, seed, samples, total_risk)

    mitigations_needed = []
    seen = set()
    for a in sorted(per, key=lambda x: -x["risk"]):
        if a["risk"] < 4 or a["mitigated_by"]:
            continue
        for h in a["hits"]:
            if h["risk"] >= 4 and h["rid"] not in seen:
                seen.add(h["rid"])
                mitigations_needed.append(_MIT_FIX.get(
                    h["rid"], f"{h['title']} — safe tareeqa socho (review + second check)"))
    for c in cascades:
        mitigations_needed.append(c["note"] + " — mitigate karo")

    verdict = _verdict_for(total_risk, p_success)
    sim_id = "SIM-" + datetime.now().strftime("%Y%m%d-%H%M%S")
    plan_line = " | ".join(actions)[:220]
    sim = {
        "id": sim_id, "ts": time.time(), "actions": len(per), "samples": samples,
        "seed": seed, "scenario": scenario or "", "plan": plan_line,
        "per_action": per, "tags": sorted(tags), "cascades": cascades,
        "max_risk": total_risk, "risk_map": risk_map, "outcomes": outcomes,
        "counterfactual": counter, "mitigations_needed": mitigations_needed[:8],
        "verdict": verdict,
    }
    if save:
        _append_history({"id": sim_id, "ts": datetime.now().strftime("%Y-%m-%d %H:%M"),
                         "actions": len(per), "max_risk": total_risk, "verdict": verdict,
                         "p_success": p_success, "scenario": scenario or "",
                         "plan": plan_line})
    return sim


def simulate_plan(plan, scenario=None, samples=SAMPLES, save=False):
    """Public helper for other modules (planner/action_safety integration point)."""
    return simulate(plan, scenario=scenario, samples=samples, save=save)


def quick_risk(action):
    """Single action -> (risk 0-10, verdict hint)."""
    a = analyze_action(action)
    v = _verdict_for(a["risk_eff"], None)
    return a["risk_eff"], v


# ============================================================
# REPORTS
# ============================================================
def report_string(sim):
    if not sim:
        return "❌ Plan parse nahi hua — '1. step 2. step' ya 'step; step' likho."
    lines = []
    lines.append(f"🌍 CONSEQUENCE SIMULATION {sim['id']} — {sim['actions']} step · "
                 f"{sim['samples']} sims · seed {sim['seed']:08x}")
    lines.append("─" * 56)
    if sim.get("scenario"):
        note = SCENARIOS.get(sim["scenario"], {}).get("note", "")
        if note:
            lines.append(f"🎬 {note}")
    lines.append("📋 PLAN:")
    for i, a in enumerate(sim["per_action"], 1):
        lines.append(f"   {i}. {a['text'][:70]}")
    lines.append("─" * 56)
    lines.append("🔍 PER-ACTION:")
    for i, a in enumerate(sim["per_action"], 1):
        if a["risk"] <= 0:
            lines.append(f"   {i}. ✅ koi known hazard nahi · ⏱️ {_fmt_time(a['time'])}")
            continue
        mit = f" · ✅ mitigated {a['risk']:.0f}→{a['risk_eff']:.1f}" if a["mitigated_by"] else ""
        lines.append(f"   {i}. {_risk_icon(a['risk_eff'])} {a['risk_eff']:.1f}/10 · "
                     f"{_rev_icon(a['rev'])} {a['rev']} · ⏱️ {_fmt_time(a['time'])} · "
                     f"{_fmt_money(a['cost'])} · fail {a['p_eff'] * 100:.0f}%{mit}")
        for h in a["hits"][:3]:
            lines.append(f"      ⚑ {h['rid']} {h['title'][:58]}")
    if sim["cascades"]:
        lines.append("─" * 56)
        lines.append("⛓️ CASCADES:")
        for c in sim["cascades"]:
            lines.append(f"   • {c['note']}  (+{c['add']} risk)")
    lines.append("─" * 56)
    rmap = " · ".join(f"{k} {v:.1f}/10" for k, v in sorted(sim["risk_map"].items()) if v > 0) \
        or "koi risk nahi"
    lines.append(f"🗺️ RISK MAP: {rmap}  →  TOTAL {sim['max_risk']:.1f}/10")
    o = sim["outcomes"]
    lines.append(f"🎲 OUTCOMES ({sim['samples']} sims, success {o['p_success'] * 100:.0f}%):")
    lines.append(f"   🟢 best(p10):     {_fmt_time(o['best']['time'])} · "
                 f"{_fmt_money(o['best']['cost'])} · risk {o['best']['risk']:.1f}")
    lines.append(f"   🔵 expected(p50): {_fmt_time(o['expected']['time'])} · "
                 f"{_fmt_money(o['expected']['cost'])} · risk {o['expected']['risk']:.1f}")
    lines.append(f"   🔴 worst(p90):    {_fmt_time(o['worst']['time'])} · "
                 f"{_fmt_money(o['worst']['cost'])} · risk {o['worst']['risk']:.1f}")
    cf = sim["counterfactual"]
    if cf.get("found"):
        lines.append(f"💡 COUNTERFACTUAL: {cf['note']} (risk {cf['risk_before']:.1f}→{cf['risk_after']:.1f})")
    if sim["mitigations_needed"]:
        lines.append("🛠️ MITIGATIONS (execute se pehle):")
        for m in sim["mitigations_needed"][:5]:
            lines.append(f"   • {m}")
    lines.append(f"🏁 VERDICT: {sim['verdict']}")
    return "\n".join(lines)


def predict_report(action):
    if not action:
        return "❌ Format: world predict <action>"
    a = analyze_action(action)
    _, v = quick_risk(action)
    lines = [f"🔮 QUICK PREDICT — {action[:70]}", "─" * 56]
    if a["risk"] <= 0:
        lines.append("✅ Koi known hazard rule match nahi hua — routine action lagta hai.")
    else:
        lines.append(f"{_risk_icon(a['risk_eff'])} risk {a['risk_eff']:.1f}/10 · "
                     f"{_rev_icon(a['rev'])} {a['rev']} · ⏱️ {_fmt_time(a['time'])}")
        for h in a["hits"][:4]:
            fix = _MIT_FIX.get(h["rid"], "")
            fix_s = f" → {fix}" if fix else ""
            lines.append(f"   ⚑ {h['rid']} {h['title']}{fix_s}")
    lines.append(f"🏁 {v}")
    return "\n".join(lines)


def compare_string(plan_a, plan_b):
    sa = simulate(plan_a, samples=150, save=False)
    sb = simulate(plan_b, samples=150, save=False)
    if not sa or not sb:
        return "❌ Dono plans parse karo: world compare <planA> vs <planB>"
    winner = "A" if (sa["max_risk"], -sa["outcomes"]["p_success"]) < \
        (sb["max_risk"], -sb["outcomes"]["p_success"]) else "B"
    lines = ["⚖️ COUNTERFACTUAL COMPARE (150 sims each)", "─" * 56,
             f"A) {sa['plan'][:70]}", f"   risk {sa['max_risk']:.1f} · "
             f"success {sa['outcomes']['p_success'] * 100:.0f}% · {sa['verdict']}",
             f"B) {sb['plan'][:70]}", f"   risk {sb['max_risk']:.1f} · "
             f"success {sb['outcomes']['p_success'] * 100:.0f}% · {sb['verdict']}",
             "─" * 56]
    if winner == "A":
        lines.append(f"🏆 BEHTAR: A (risk {sa['max_risk']:.1f} vs {sb['max_risk']:.1f})")
    elif winner == "B":
        lines.append(f"🏆 BEHTAR: B (risk {sb['max_risk']:.1f} vs {sa['max_risk']:.1f})")
    else:
        lines.append("🤝 Dono barabar — details dekho")
    return "\n".join(lines)


# ============================================================
# TEACH / KNOW / HISTORY / STATS / HELP
# ============================================================
def teach(rest):
    if not rest:
        return ("📚 Naya rule sikhane ka format:\n"
                "   world teach when <pattern> risk <0-10> [domain <d>] [time <s>] "
                "[cost <usd>] [mit <pattern>] note <text>\n"
                "   Misal: world teach when 'test server' risk 7 note Test server par kaam "
                "mit staging")
    m = re.match(r"(?:(?:when)\s+)?(?P<p>.+?)\s+risk\s+(?P<r>\d+(?:\.\d+)?)"
                 r"(?:\s+domain\s+(?P<d>\w+))?(?:\s+time\s+(?P<t>\d+))?"
                 r"(?:\s+cost\s+(?P<c>\d+(?:\.\d+)?))?(?:\s+mit\s+(?P<m>.+?))?"
                 r"(?:\s+note\s+(?P<n>.+))?\s*$", rest, re.I)
    if not m:
        return "❌ Parse nahi hua — format: world teach when <pattern> risk <n> [mit <pattern>] note <text>"
    pat = m.group("p").strip().strip("'\"")
    try:
        re.compile(pat)
    except re.error as e:
        return f"❌ Pattern invalid regex: {e}"
    risk = min(10.0, float(m.group("r")))
    taught = _load_json(TAUGHT_FILE, [])
    if not isinstance(taught, list):
        taught = []
    rid = f"U-{len(taught) + 1:02d}"
    rev = "irreversible" if risk >= 8 else ("partial" if risk >= 3 else "reversible")
    note = (m.group("n") or pat)[:80]
    rec = {"rid": rid, "domain": (m.group("d") or "custom"), "pattern": pat,
           "title": note, "risk": risk, "rev": rev,
           "time": int(m.group("t") or DEFAULT_ACTION_TIME),
           "cost": float(m.group("c") or 0), "p": 0.15,
           "mit": (m.group("m") or "").strip(),
           "tags": ["custom", (m.group("d") or "custom")]}
    taught.append(rec)
    _atomic_write(TAUGHT_FILE, taught)
    return (f"✅ Rule sikh liya: {rid} — '{pat}' risk {risk:.0f}/10 "
            f"({rec['domain']}, {'irreversible' if rev == 'irreversible' else rec['rev']})\n"
            f"   Ab se ye pattern har simulation me count hoga.")


def know(query):
    q = (query or "").strip().lower()
    if not q:
        return "🧠 Topics: " + ", ".join(sorted(KNOWLEDGE.keys()))
    lines = []
    for topic in sorted(KNOWLEDGE):
        facts = KNOWLEDGE[topic]
        if q in topic or any(q in f.lower() for f in facts):
            lines.append(f"🧠 {topic.upper()}")
            for f in facts:
                lines.append(f"   • {f}")
    rule_hits = []
    for r in all_rules():
        if q in r["rid"].lower() or q in r["title"].lower() or q in r["pattern"].lower():
            rule_hits.append(f"   ⚑ {r['rid']} {r['title']} (risk {r['risk']:.0f}/10)")
    if rule_hits:
        lines.append("📏 MATCHING RULES:")
        lines.extend(rule_hits[:6])
    if not lines:
        return (f"❌ '{q}' par kuch nahi mila — try: " + ", ".join(sorted(KNOWLEDGE.keys())[:12]))
    return "\n".join(lines)


def history_report():
    hist = _load_json(HISTORY_FILE, [])
    if not isinstance(hist, list) or not hist:
        return "📜 Koi simulation history nahi — 'world simulate <plan>' chalao."
    lines = [f"📜 SIMULATION HISTORY (last {min(len(hist), 10)} of {len(hist)})", "─" * 56]
    for h in hist[-10:]:
        lines.append(f"   {h.get('id', '?')} · {h.get('ts', '')} · {h.get('actions', 0)} steps · "
                     f"risk {h.get('max_risk', 0)} · {h.get('verdict', '')}")
        lines.append(f"      └ {h.get('plan', '')[:66]}")
    return "\n".join(lines)


def stats_report():
    rules = all_rules()
    doms = {}
    for r in rules:
        doms[r["domain"]] = doms.get(r["domain"], 0) + 1
    taught = _load_taught()
    hist = _load_json(HISTORY_FILE, [])
    hist = hist if isinstance(hist, list) else []
    last = hist[-1] if hist else None
    lines = [f"🌍 WORLD MODEL STATS",
             f"   Rules: {len(rules)} ({len(_RULES)} builtin + {len(taught)} taught) · " +
             " · ".join(f"{k} {v}" for k, v in sorted(doms.items())),
             f"   Knowledge topics: {len(KNOWLEDGE)} · Scenarios: {len(SCENARIOS)} · Cascades: {len(CASCADES)}",
             f"   History: {len(hist)} sims" + (f" · last {last.get('id')} "
             f"risk {last.get('max_risk')} {last.get('verdict')}" if last else "")]
    return "\n".join(lines)


def _help():
    return ("🌍 WORLD MODEL & CONSEQUENCE SIMULATOR — COMMANDS\n"
            "  world simulate <plan>     — plan ka virtual experiment (best/expected/worst)\n"
            "      plan formats: \"1. x 2. y\" · \"x; y; z\" · \"x | y\" · \"x phir y\"\n"
            "      scenario: \"world simulate <plan> @disk_full\"\n"
            "      scenarios: @disk_full @network_down @power_unstable @tight_budget @night\n"
            "  world predict <action>    — ek action ka quick risk + fix\n"
            "  world compare <A> vs <B>  — do plans ka counterfactual comparison\n"
            "  world know <topic>        — duniya ka knowledge (gravity, git, money, human...)\n"
            "  world teach ...           — naya rule sikhao (format ke liye 'world teach')\n"
            "  world history | stats     — simulation history / rule stats\n"
            "  world selftest            — module self-test (19 checks, zero-LLM)")


# ============================================================
# COMMAND ROUTER
# ============================================================
def world_command(text):
    t = (text or "").strip()
    if not t:
        return None
    m = re.match(r"^(?:world|consequence)\b\s*(.*)$", t, re.I)
    if not m:
        return None
    rest = m.group(1).strip()
    low = rest.lower()
    if not rest or low in ("help", "commands", "?"):
        return _help()
    if low.startswith("simulate"):
        plan = rest[len("simulate"):].strip()
        if not plan:
            return "❌ Format: world simulate <plan>  — misal: world simulate 1. database migration 2. deploy karo"
        scen = None
        sm = re.search(r"@(\w+)\s*$", plan)
        if sm:
            name = sm.group(1).lower()
            if name in SCENARIOS:
                scen = name
                plan = plan[:sm.start()].strip()
            else:
                return f"❌ Unknown scenario '{sm.group(1)}' — available: {', '.join(SCENARIOS)}"
        return report_string(simulate(plan, scenario=scen))
    if low.startswith("predict"):
        return predict_report(rest[len("predict"):].strip())
    if low.startswith("compare"):
        body = rest[len("compare"):].strip()
        if " vs " not in body:
            return "❌ Format: world compare <planA> vs <planB>"
        a, b = body.split(" vs ", 1)
        return compare_string(a.strip(), b.strip())
    if low.startswith(("teach", "sikhao")):
        cut = "teach" if low.startswith("teach") else "sikhao"
        return teach(rest[len(cut):].strip())
    if low.startswith(("know", "knowledge")):
        parts = rest.split(None, 1)
        return know(parts[1] if len(parts) > 1 else "")
    if low.startswith("history"):
        return history_report()
    if low.startswith("stats"):
        return stats_report()
    if low.startswith("selftest"):
        p, n, lines = self_test()
        return "\n".join([f"🧪 WORLD MODEL SELFTEST: {p}/{n} PASS"] + lines[2:])
    # fallback — poori cheez plan samjh kar simulate
    return report_string(simulate(rest))


# ============================================================
# SELF TEST (19 checks, zero-LLM, sandboxed)
# ============================================================
def self_test():
    global TAUGHT_FILE, HISTORY_FILE
    old_t, old_h = TAUGHT_FILE, HISTORY_FILE
    tmp = tempfile.mkdtemp(prefix="oktimas_world_")
    TAUGHT_FILE = os.path.join(tmp, "world_rules.json")
    HISTORY_FILE = os.path.join(tmp, "world_history.json")
    checks = []

    def ck(name, fn):
        try:
            ok, detail = fn()
        except Exception as e:
            ok, detail = False, f"EXC {type(e).__name__}: {e}"
        checks.append((name, ok, detail))

    def c_parse():
        a = parse_plan("1. backup lo\n2. files delete karo\n3. deploy karo")
        b = parse_plan("a; b | c")
        c = parse_plan("files hatao phir backup lo")
        d = parse_plan("1. a 2. b 3. c")
        ok = len(a) == 3 and len(b) == 3 and len(c) == 2 and len(d) == 3
        return ok, f"numbered=3 sep=3 phir=2 inline=3 -> {len(a)},{len(b)},{len(c)},{len(d)}"

    def c_rmrf():
        a = analyze_action("rm -rf / chala do")
        ok = a["risk"] >= 8 and any(h["rid"] == "D-01" for h in a["hits"]) and a["rev"] == "irreversible"
        return ok, f"risk={a['risk']} rev={a['rev']} hits={len(a['hits'])}"

    def c_delete():
        a = analyze_action("purani files delete karo")
        ok = any(h["rid"] == "D-02" for h in a["hits"]) and a["risk"] >= 4
        return ok, f"risk={a['risk']} D-02={'D-02' in [h['rid'] for h in a['hits']]}"

    def c_drop():
        a = analyze_action("users table drop table karo")
        ok = any(h["rid"] == "D-03" for h in a["hits"]) and a["rev"] == "irreversible"
        return ok, f"risk={a['risk']} rev={a['rev']}"

    def c_mit():
        good = simulate("1. pura backup lo\n2. files delete karo", samples=50, save=False)
        bad = simulate("1. files delete karo\n2. backup lo", samples=50, save=False)
        ag = good["per_action"][1]
        ab = bad["per_action"][0]
        ok = ag["risk_eff"] < ag["risk"] and ab["risk_eff"] == ab["risk"]
        ok = ok and not any("data loss" in c["note"] for c in good["cascades"])
        ok = ok and any("data loss" in c["note"] for c in bad["cascades"])
        return ok, (f"good {ag['risk']:.0f}->{ag['risk_eff']:.1f} · "
                    f"bad stays {ab['risk_eff']:.1f} · cascade good={len(good['cascades'])} bad={len(bad['cascades'])}")

    def c_struct():
        sim = simulate("1. deploy karo\n2. db migration chalao\n3. backup lo", samples=80, save=False)
        need = {"per_action", "risk_map", "outcomes", "verdict", "cascades",
                "counterfactual", "mitigations_needed", "seed"}
        ok = need <= set(sim.keys()) and len(sim["per_action"]) == 3
        return ok, f"keys ok={need <= set(sim.keys())} actions={len(sim['per_action'])}"

    def c_pct():
        sim = simulate("1. production deploy karo\n2. db migration chalao\n3. backup lo", samples=150, save=False)
        o = sim["outcomes"]
        ok = o["best"]["time"] <= o["expected"]["time"] <= o["worst"]["time"]
        return ok, f"{o['best']['time']}<={o['expected']['time']}<={o['worst']['time']}"

    def c_det():
        p = "1. database migration chalao\n2. deploy karo"
        s1 = simulate(p, samples=120, save=False)
        s2 = simulate(p, samples=120, save=False)
        ok = s1["seed"] == s2["seed"] and s1["outcomes"] == s2["outcomes"]
        return ok, f"seed={s1['seed']:08x} equal_outcomes={s1['outcomes'] == s2['outcomes']}"

    def c_scen():
        a = analyze_action("purani files delete karo")
        base = _scen_prob(a, None)
        df = _scen_prob(a, "disk_full")
        ok = df >= base and df > base
        return ok, f"base={base} disk_full={df}"

    def c_cf():
        sim = simulate("1. rm -rf data folder\n2. backup lo", samples=60, save=False)
        cf = sim["counterfactual"]
        ok = cf["found"] and cf["risk_after"] <= cf["risk_before"]
        return ok, f"found={cf['found']} {cf['risk_before']:.1f}->{cf['risk_after']:.1f}"

    def c_compare():
        s = compare_string("1. rm -rf sab delete karo", "1. backup lo 2. files delete karo")
        ok = "BEHTAR: B" in s
        return ok, s.splitlines()[-1][:60]

    def c_teach():
        r = teach("when test hazard xyz risk 9 domain digital mit care note Test hazard hai")
        a = analyze_action("test hazard xyz par care karo")
        persisted = _load_taught()
        ok = ("✅" in r and a["risk"] >= 9 and len(persisted) == 1
              and persisted[0]["rid"] == "U-01")
        ok = ok and a["risk_eff"] < a["risk"]
        return ok, f"risk={a['risk']} taught={len(persisted)}"

    def c_know():
        s = know("git")
        ok = "GIT" in s and "force" in s.lower()
        return ok, f"len={len(s)}"

    def c_hist():
        n0 = len(_load_json(HISTORY_FILE, []))
        simulate("1. notes likho", samples=20, save=True)
        hist = _load_json(HISTORY_FILE, [])
        ok = len(hist) == n0 + 1 and str(hist[-1].get("id", "")).startswith("SIM-")
        return ok, f"{n0}->{len(hist)} id={hist[-1].get('id') if hist else '?'}"

    def c_router():
        h = world_command("world help")
        st = world_command("world stats")
        n = world_command("hello there")
        ok = ("COMMANDS" in h and "Rules" in st and n is None)
        return ok, f"help={'COMMANDS' in h} stats={'Rules' in st} none={n is None}"

    def c_verdict():
        blocked = simulate("1. rm -rf / 2. drop table users", samples=60, save=False)
        safe = simulate("1. notes likho project ka", samples=40, save=False)
        ok = "BLOCKED" in blocked["verdict"] and "SAFE" in safe["verdict"]
        return ok, f"blocked={blocked['verdict']} safe={safe['verdict']}"

    def c_quick():
        r, v = quick_risk("rm -rf / karo")
        ok = r >= 8
        return ok, f"risk={r} verdict={v}"

    def c_scen_router():
        s = world_command("world simulate 1. files delete karo @disk_full")
        bad = world_command("world simulate 1. x @bad_scen")
        ok = "Scenario: disk full" in s and "Unknown scenario" in bad
        return ok, f"disk_full_ok={'Scenario: disk full' in s} bad_ok={'Unknown scenario' in bad}"

    def c_fallback():
        s = world_command("world 1. backup lo 2. deploy karo")
        ok = s and "CONSEQUENCE SIMULATION" in s
        return ok, "fallback->simulate ok" if ok else "fail"

    ck("parse-formats", c_parse)
    ck("rm-rf-detection", c_rmrf)
    ck("delete-detection", c_delete)
    ck("drop-durability", c_drop)
    ck("mitigation-order", c_mit)
    ck("simulate-structure", c_struct)
    ck("percentile-order", c_pct)
    ck("determinism", c_det)
    ck("scenario-boost", c_scen)
    ck("counterfactual", c_cf)
    ck("compare-winner", c_compare)
    ck("teach-persist", c_teach)
    ck("knowledge", c_know)
    ck("history-append", c_hist)
    ck("router", c_router)
    ck("verdicts", c_verdict)
    ck("quick-risk", c_quick)
    ck("scenario-router", c_scen_router)
    ck("fallback-plan", c_fallback)

    TAUGHT_FILE, HISTORY_FILE = old_t, old_h
    shutil.rmtree(tmp, ignore_errors=True)
    passed = sum(1 for _, ok, _ in checks if ok)
    lines = [f"🧪 WORLD MODEL self-test: {passed}/{len(checks)} PASS", "─" * 50]
    for name, ok, detail in checks:
        lines.append(f"  {'✅' if ok else '❌'} {name} — {detail}")
    return passed, len(checks), lines


if __name__ == "__main__":
    p, n, lines = self_test()
    for line in lines:
        print(line)
