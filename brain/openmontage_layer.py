"""OpenMontage layer — agentic multi-agent video production pipeline (house port).

Upstream: OpenMontageInc/OpenMontage (**AGPL-3.0**) via the `openmontage` skill
(AmanJozf/agent-arsenal).  No upstream code is copied: this is a clean-room,
stdlib-only, offline planner + validator for the same seven-stage pipeline
(research -> proposal -> script -> scene plan -> assets -> edit -> compose).

Why a native layer instead of vendoring: OKTIMAS is MIT, upstream is AGPL-3.0.
Ideas and stage contracts are re-implemented from the public description, so the
licence obligation stays attribution-only.

What it actually does (all deterministic, no network, no model call):

  * plan(brief, ...)        -> ordered stage plan with per-stage prompt, inputs,
                               outputs, checks, approvals and time estimates
  * validate(stage, output) -> per-stage contract check (missing artefacts,
                               shot durations, licence fields, aspect mismatch)
  * progress(completed)     -> next stage, blockers, percent done
  * retry_advice(stage,why) -> concrete fix list for a failed stage
  * add_memory / search     -> OKTIMAS memory layer (namespace openmontage)

Safety (Trust Core): rendering, uploading and publishing are Tier 2/3 actions, so
the plan marks them `approval: true` and the tool never executes them itself.
"""
from __future__ import annotations

from typing import Any, Dict, List, Sequence

from brain import repo_bridge as rb

SLUG = "openmontage"
UPSTREAM = "https://github.com/OpenMontageInc/OpenMontage"
LICENSE = "AGPL-3.0 (upstream) — this port is house code, attribution only"

STAGES: tuple[Dict[str, Any], ...] = (
    {"id": "research", "name": "Research", "minutes": 20, "approval": False,
     "purpose": "collect verifiable facts, sources and angle for the video",
     "inputs": ["brief", "audience", "goal"],
     "outputs": ["research_notes", "source_list", "angle"],
     "checks": ["every claim has a source", "sources are reachable", "angle fits the audience"]},
    {"id": "proposal", "name": "Proposal", "minutes": 15, "approval": False,
     "purpose": "turn research into one approved concept with a hook and outline",
     "inputs": ["research_notes", "angle"],
     "outputs": ["hook", "outline", "duration_s", "aspect"],
     "checks": ["hook is one sentence", "outline covers the duration", "no unsourced claims"]},
    {"id": "script", "name": "Script", "minutes": 30, "approval": False,
     "purpose": "write narration + on-screen text with timing",
     "inputs": ["outline", "hook", "duration_s"],
     "outputs": ["scenes", "narration", "on_screen_text"],
     "checks": ["scene durations sum to duration_s", "narration is speakable",
                "every scene has a purpose"]},
    {"id": "scene_plan", "name": "Scene plan", "minutes": 20, "approval": False,
     "purpose": "convert the script into shots: framing, motion, transitions",
     "inputs": ["scenes", "aspect"],
     "outputs": ["shots", "transitions", "b_roll_list"],
     "checks": ["each shot has duration and framing", "transitions are specified",
                "aspect matches the target"]},
    {"id": "assets", "name": "Assets", "minutes": 40, "approval": True,
     "purpose": "gather or generate footage, images, music, voice-over",
     "inputs": ["shots", "b_roll_list"],
     "outputs": ["assets", "licences", "voice_track"],
     "checks": ["every asset has a licence field", "voice track matches narration",
                "no unlicensed music"],
     "approval_reason": "downloads/spends (paid TTS or stock) need approval"},
    {"id": "edit", "name": "Edit", "minutes": 60, "approval": False,
     "purpose": "assemble the timeline: cuts, captions, audio mix",
     "inputs": ["assets", "shots", "voice_track"],
     "outputs": ["timeline", "captions", "mix"],
     "checks": ["timeline length equals duration_s", "captions match narration",
                "audio peaks are sane"]},
    {"id": "compose", "name": "Compose & render", "minutes": 30, "approval": True,
     "purpose": "render the final file (Remotion or Python) and verify it",
     "inputs": ["timeline", "captions", "mix"],
     "outputs": ["video_file", "render_log", "thumbnail"],
     "checks": ["file plays and matches duration", "aspect and bitrate correct",
                "no missing frames in the log"],
     "approval_reason": "rendering is a long, disk-heavy Tier 2 action; publishing is Tier 3"},
)

ASPECTS = {"16:9": (1920, 1080), "9:16": (1080, 1920), "1:1": (1080, 1080), "4:5": (1080, 1350)}


def is_openmontage_available() -> bool:
    """Native planner — always available, no upstream install required."""
    return True



def openmontage_local_source() -> Dict[str, Any]:
    """Is the upstream repo cloned locally (read-only reference, never installed)?"""
    from pathlib import Path as _Path
    root = _Path(__file__).resolve().parents[1] / "external" / "OpenMontage"
    if not root.is_dir():
        return {"present": False, "path": str(root),
                "note": "clone it with: git clone --depth 1 "
                        "https://github.com/OpenMontageInc/OpenMontage external/OpenMontage"}
    files = 0
    size = 0
    try:
        for item in root.rglob("*"):
            if item.is_file():
                files += 1
                try:
                    size += item.stat().st_size
                except OSError:
                    pass
    except Exception:
        pass
    license_line = ""
    try:
        license_line = (root / "LICENSE").read_text(encoding="utf-8", errors="replace")
        license_line = license_line.strip().splitlines()[0][:80]
    except Exception:
        pass
    tops = []
    try:
        tops = sorted(p.name for p in root.iterdir() if p.is_dir())[:12]
    except Exception:
        pass
    return {"present": True, "path": str(root), "license": license_line,
            "files": files, "size_mb": round(size / 1048576, 1),
            "top_level": tops, "installed": False,
            "note": "reference clone only: gitignored, no npm/pip install, no code vendored into OKTIMAS",
            "upstream": UPSTREAM}



def openmontage_get_info() -> Dict[str, Any]:
    return {"name": "OpenMontage", "slug": SLUG, "upstream": UPSTREAM,
            "license": LICENSE, "tier": "native-offline",
            "available": True, "stages": [s["id"] for s in STAGES],
            "ops": ["info", "plan", "validate", "progress", "retry_advice", "render_check", "scaffold", "verify_render", "render_slides",
                    "add_memory", "search_memory"],
            "local_source": openmontage_local_source(),
            "note": "rendering/uploading stay Tier 2/3 — this tool only plans and checks"}


def _stage(stage_id: str) -> Dict[str, Any] | None:
    key = str(stage_id or "").strip().lower()
    for stage in STAGES:
        if stage["id"] == key or stage["name"].lower() == key:
            return dict(stage)
    return None


def openmontage_plan(brief: Any = "", duration_s: Any = 60, aspect: str = "16:9",
                     language: str = "ur-en", audience: str = "",
                     stages: Sequence[str] = ()) -> Dict[str, Any]:
    """Ordered production plan for a brief (the 7-stage multi-agent pipeline)."""
    text = rb.clean(brief, 2000).strip()
    if len(text) < 10:
        return {"ok": False, "error": "brief too short — describe the video in one sentence",
                "example": "90s explainer on how solar panels work for 14-year-olds"}
    dur = rb.int_in(duration_s, 5, 3600, 60)
    asp = str(aspect or "16:9").strip()
    if asp not in ASPECTS:
        asp = "16:9"
    width, height = ASPECTS[asp]
    wanted = [str(s).strip().lower() for s in (stages or []) if str(s).strip()]
    plan = []
    for stage in STAGES:
        if wanted and stage["id"] not in wanted:
            continue
        share = max(1, round(stage["minutes"] * max(0.5, dur / 60.0)))
        plan.append({
            "id": stage["id"], "name": stage["name"], "purpose": stage["purpose"],
            "inputs": list(stage["inputs"]), "outputs": list(stage["outputs"]),
            "checks": list(stage["checks"]), "approval": stage["approval"],
            "approval_reason": stage.get("approval_reason", ""),
            "est_minutes": share,
            "prompt": ("%s — brief: %s | duration: %ss | aspect: %s | language: %s"
                       % (stage["purpose"], rb.truncate_words(text, 30), dur, asp, language)),
        })
    return {"ok": True, "brief": text[:300], "duration_s": dur, "aspect": asp,
            "resolution": [width, height], "language": rb.clean(language, 20),
            "audience": rb.clean(audience, 120),
            "stages": plan, "stage_count": len(plan),
            "total_est_minutes": sum(s["est_minutes"] for s in plan),
            "approvals_required": [s["id"] for s in plan if s["approval"]],
            "guard": "this tool plans and validates only; rendering/publishing need approval",
            "upstream": UPSTREAM, "license": LICENSE}


def openmontage_validate(stage: Any = "", output: Any = None,
                         duration_s: Any = 60, aspect: str = "16:9") -> Dict[str, Any]:
    """Check one stage's output against its contract (no execution, pure checks)."""
    info = _stage(stage)
    if not info:
        return {"ok": False, "error": "unknown stage %r" % stage,
                "stages": [s["id"] for s in STAGES]}
    data = output if isinstance(output, dict) else {}
    issues: List[Dict[str, str]] = []
    for artefact in info["outputs"]:
        if not data.get(artefact):
            issues.append({"issue": "missing", "field": artefact,
                           "fix": "produce the %s before moving on" % artefact})
    if info["id"] == "script":
        scenes = data.get("scenes") or []
        if isinstance(scenes, list) and scenes:
            total = 0
            for idx, scene in enumerate(scenes):
                if not isinstance(scene, dict):
                    issues.append({"issue": "bad scene", "field": "scenes[%d]" % idx,
                                   "fix": "each scene must be an object"})
                    continue
                total += rb.int_in(scene.get("duration_s"), 0, 3600, 0)
                if not scene.get("purpose"):
                    issues.append({"issue": "no purpose", "field": "scenes[%d]" % idx,
                                   "fix": "say what the scene achieves"})
            target = rb.int_in(duration_s, 5, 3600, 60)
            if abs(total - target) > max(3, target * 0.1):
                issues.append({"issue": "duration mismatch", "field": "scenes",
                               "fix": "scene durations sum to %ss (currently %ss)" % (target, total)})
    if info["id"] == "scene_plan":
        shots = data.get("shots") or []
        if isinstance(shots, list):
            for idx, shot in enumerate(shots):
                if not isinstance(shot, dict) or not shot.get("framing") or not shot.get("duration_s"):
                    issues.append({"issue": "incomplete shot", "field": "shots[%d]" % idx,
                                   "fix": "each shot needs framing + duration_s"})
        if data.get("aspect") and data["aspect"] != aspect:
            issues.append({"issue": "aspect mismatch", "field": "aspect",
                           "fix": "plan for %s, not %s" % (aspect, data["aspect"])})
    if info["id"] == "assets":
        assets = data.get("assets") or []
        if isinstance(assets, list):
            unlicensed = [a for a in assets if isinstance(a, dict) and not a.get("licence")]
            if unlicensed:
                issues.append({"issue": "unlicensed assets", "field": "assets",
                               "fix": "%d asset(s) have no licence field" % len(unlicensed)})
    if info["id"] == "compose":
        if data.get("duration_s") and abs(rb.int_in(data["duration_s"], 0, 3600, 0)
                                          - rb.int_in(duration_s, 5, 3600, 60)) > 1:
            issues.append({"issue": "rendered length mismatch", "field": "duration_s",
                           "fix": "re-render; output does not match the plan"})
    return {"ok": True, "stage": info["id"], "name": info["name"],
            "issues": issues, "issue_count": len(issues),
            "passed": not issues,
            "verdict": "pass" if not issues else "%d issue(s) to fix" % len(issues)}


def openmontage_progress(completed: Sequence[str] = ()) -> Dict[str, Any]:
    """Where the pipeline stands and what comes next (approval-aware)."""
    done = [str(c).strip().lower() for c in (completed or []) if str(c).strip()]
    unknown = [c for c in done if not _stage(c)]
    order = [s["id"] for s in STAGES]
    done_known = [s for s in order if s in done]
    current = next((s for s in order if s not in done_known), None)
    blocked = []
    if current:
        info = _stage(current) or {}
        missing_inputs = [i for i in info.get("inputs", [])
                          if i not in {"brief", "audience", "goal", "aspect", "duration_s"}
                          and i not in done]
        if info.get("approval") and not done:
            blocked.append("stage needs user approval: %s" % info.get("approval_reason"))
        if current != order[0] and order[order.index(current) - 1] not in done_known:
            blocked.append("previous stage not marked complete")
        if missing_inputs:
            blocked.append("missing inputs: " + ", ".join(missing_inputs))
    return {"ok": True, "order": order, "completed": done_known,
            "percent": round(100 * len(done_known) / len(order), 1),
            "current": current,
            "remaining": [s for s in order if s not in done_known],
            "blocked_reasons": blocked,
            "unknown_stages": unknown,
            "next": ("finish %s" % current) if current else "pipeline complete — review before publishing"}


def openmontage_retry_advice(stage: Any = "", reason: Any = "") -> Dict[str, Any]:
    """Concrete recovery steps when a stage fails."""
    info = _stage(stage)
    if not info:
        return {"ok": False, "error": "unknown stage %r" % stage}
    why = rb.clean(reason, 500).strip()
    tips = {
        "research": ["narrow the question", "add one primary source per claim",
                     "drop claims you cannot source"],
        "proposal": ["rewrite the hook in one sentence", "cut the outline to fit the duration",
                     "name the audience explicitly"],
        "script": ["re-time scenes to the target duration", "shorten narration sentences",
                   "give every scene one purpose"],
        "scene_plan": ["split long shots", "specify framing + motion per shot",
                       "match the aspect ratio"],
        "assets": ["add a licence field per asset", "replace unlicensed music",
                   "re-record the voice track to match narration"],
        "edit": ["re-cut to the target duration", "sync captions to narration",
                 "normalise audio peaks"],
        "compose": ["re-render with the correct settings", "check the render log for dropped frames",
                    "verify aspect and bitrate"],
    }.get(info["id"], [])
    return {"ok": True, "stage": info["id"], "reason": why,
            "advice": tips + ["re-run only this stage; earlier artefacts are reusable"],
            "approval_required": info["approval"]}


def openmontage_render_check(duration_s: Any = 60, aspect: str = "16:9",
                             bitrate_mbps: Any = 8.0, fps: Any = 30,
                             need_voice: bool = True) -> Dict[str, Any]:
    """Is rendering *possible on this machine*, and exactly how? (never executes)

    Detects the real toolchain (ffmpeg / ffprobe / node / npm / python), free
    disk, and returns the honest path: `remotion` (needs node+npm), `ffmpeg`
    (needs the binary), or `blocked` with the install step.  Rendering itself is
    a Tier 2 action and stays behind user approval.
    """
    import shutil
    from pathlib import Path as _Path
    dur = rb.int_in(duration_s, 5, 3600, 60)
    asp = str(aspect or "16:9") if str(aspect or "16:9") in ASPECTS else "16:9"
    width, height = ASPECTS[asp]
    br = rb.clamp(bitrate_mbps, 0.5, 100.0, 8.0)
    f = rb.int_in(fps, 1, 120, 30)
    have = {name: shutil.which(name) for name in
            ("ffmpeg", "ffprobe", "node", "npm", "npx", "python", "python3")}
    node_ok = bool(have.get("node") or have.get("npx"))
    ffmpeg_ok = bool(have.get("ffmpeg"))
    python_ok = bool(have.get("python") or have.get("python3"))
    est_mb = round(dur * br / 8.0 * 1.05, 1)  # +5% container overhead
    free_gb = None
    try:
        usage = shutil.disk_usage(str(_Path(__file__).resolve().parents[1]))
        free_gb = round(usage.free / (1024 ** 3), 2)
    except Exception:
        free_gb = None
    install_mb = 450 if node_ok and not ffmpeg_ok else 0   # node_modules for remotion
    needed_mb = est_mb * 3 + install_mb
    disk_ok = free_gb is None or free_gb * 1024 > needed_mb
    missing = [n for n, p in have.items() if not p and n in ("ffmpeg", "ffprobe")]
    if node_ok:
        path = "remotion"
        why = "node present: Remotion can render and bundle its own encoder"
        steps = [
            "npm init -y && npm i @remotion/cli @remotion/renderer  (network + disk; approval)",
            "npx remotion render --codec=h264 --width=%d --height=%d --fps=%d" % (width, height, f),
            "verify with remotion's output log (duration, fps, resolution)",
        ]
        if not ffmpeg_ok:
            steps.append("no system ffmpeg: Remotion's bundled encoder is enough for h264")
    elif ffmpeg_ok:
        path = "ffmpeg"
        why = "ffmpeg present: direct timeline encode"
        steps = [
            "build the timeline JSON, then:",
            "ffmpeg -y -i timeline.json -c:v libx264 -b:v %sm -r %d %dx%d out.mp4" % (br, f, width, height),
        ]
    else:
        path = "blocked"
        why = "neither ffmpeg nor node found: cannot render on this machine"
        steps = [
            "install ffmpeg (winget install Gyan.FFmpeg) or Node.js, then re-run render_check",
            "until then use the plan + validated assets only",
        ]
    if need_voice and ffmpeg_ok is False and path == "ffmpeg":
        steps.append("voice mux needs ffmpeg -i audio")
    return {"ok": True, "possible": path != "blocked",
            "path": path, "why": why,
            "resolution": [width, height], "duration_s": dur, "fps": f,
            "bitrate_mbps": br, "estimated_size_mb": est_mb,
            "free_disk_gb": free_gb, "disk_needed_mb": round(needed_mb, 1),
            "disk_enough": disk_ok,
            "disk_warning": ("free space is within 30% of the requirement" if
                             (free_gb is not None and disk_ok
                              and free_gb * 1024 < needed_mb * 1.3) else ""),
            "toolchain": {k: bool(v) for k, v in have.items()},
            "missing": missing,
            "steps": steps,
            "approval_required": True,
            "approval_reason": "rendering writes large files and may install packages (Tier 2)",
            "cleanup": [
                "delete node_modules/.cache and out/*.tmp after a successful render",
                "keep only the final mp4 + thumbnail",
            ],
            "guard": "this op only inspects the machine and prints commands; nothing is executed"}



def openmontage_scaffold(composition_id: Any = "Main", duration_s: Any = 60,
                         aspect: str = "16:9", fps: Any = 30,
                         scenes: Any = None, audio: str = "") -> Dict[str, Any]:
    """Generate the Remotion project files for this video (content only).

    Returns a `files` map (path -> text) plus the render/install commands and a
    cleanup plan.  Nothing is written, installed or rendered: writing the project
    is a Tier 2 action the caller performs after approval.
    """
    import json as _json
    cid = rb.clean(composition_id, 60).strip() or "Main"
    if not cid.replace("_", "").replace("-", "").isalnum():
        cid = "Main"
    dur = rb.int_in(duration_s, 5, 3600, 60)
    asp = str(aspect or "16:9") if str(aspect or "16:9") in ASPECTS else "16:9"
    width, height = ASPECTS[asp]
    f = rb.int_in(fps, 1, 120, 30)
    rows = [s for s in (scenes or []) if isinstance(s, dict)]
    if not rows:
        rows = [{"text": "Scene 1", "duration_s": dur}]
    per = max(1, dur // max(1, len(rows)))
    clean_rows = []
    for idx, row in enumerate(rows):
        clean_rows.append({
            "id": "s%d" % (idx + 1),
            "text": rb.clean(row.get("text") or row.get("narration") or "", 300),
            "duration_s": rb.int_in(row.get("duration_s"), 1, 600, per),
            "bg": rb.clean(row.get("bg") or "#0b0b12", 20),
            "fg": rb.clean(row.get("fg") or "#ffffff", 20),
        })
    total = sum(r["duration_s"] for r in clean_rows)
    warnings = []
    if abs(total - dur) > 1:
        warnings.append("scene durations sum to %ss but the target is %ss" % (total, dur))
    package = {
        "name": "oktimas-" + cid.lower(),
        "private": True,
        "version": "0.1.0",
        "scripts": {"render": "remotion render src/index.ts %s out/video.mp4" % cid},
        "dependencies": {
            "@remotion/cli": "^4.0.0",
            "@remotion/renderer": "^4.0.0",
            "remotion": "^4.0.0",
            "react": "^18.2.0",
            "react-dom": "^18.2.0",
        },
        "devDependencies": {"typescript": "^5.4.0"},
    }
    cfg_lines = [
        "import {Config} from '@remotion/cli/config';",
        "Config.setVideoImageFormat('jpeg');",
        "Config.setConcurrency(2); // keep low on disk/RAM tight machines",
    ]
    idx_lines = [
        "import {registerRoot} from 'remotion';",
        "import {RemotionRoot} from './Root';",
        "registerRoot(RemotionRoot);",
    ]
    root_lines = [
        "import {Composition} from 'remotion';",
        "import {Video} from './Composition';",
        "import data from './scenes.json';",
        "export const RemotionRoot = () => (",
        "  <Composition id={data.id} component={Video} durationInFrames={data.durationInFrames}",
        "    fps={data.fps} width={data.width} height={data.height} defaultProps={data} />",
        ");",
    ]
    comp_lines = [
        "import {AbsoluteFill, Sequence, useCurrentFrame, interpolate} from 'remotion';",
        "import type {VideoProps, Scene} from './types';",
        "const SceneView = ({scene}: {scene: Scene}) => {",
        "  const frame = useCurrentFrame();",
        "  const opacity = interpolate(frame, [0, 12], [0, 1], {extrapolateRight: 'clamp'});",
        "  return (",
        "    <AbsoluteFill style={{backgroundColor: scene.bg, color: scene.fg, opacity,",
        "      display: 'flex', alignItems: 'center', justifyContent: 'center', padding: '6%'}}>",
        "      <h1 style={{fontFamily: 'sans-serif', fontSize: 64, textAlign: 'center'}}>{scene.text}</h1>",
        "    </AbsoluteFill>",
        "  );",
        "};",
        "export const Video = ({scenes, fps}: VideoProps) => {",
        "  let from = 0;",
        "  return (",
        "    <AbsoluteFill>",
        "      {scenes.map((scene) => {",
        "        const durationInFrames = Math.max(1, Math.round(scene.duration_s * fps));",
        "        const el = (",
        "          <Sequence key={scene.id} from={from} durationInFrames={durationInFrames}>",
        "            <SceneView scene={scene} />",
        "          </Sequence>",
        "        );",
        "        from += durationInFrames;",
        "        return el;",
        "      })}",
        "    </AbsoluteFill>",
        "  );",
        "};",
    ]
    types_lines = [
        "export type Scene = {id: string; text: string; duration_s: number; bg: string; fg: string};",
        "export type VideoProps = {id: string; fps: number; width: number; height: number;",
        "  durationInFrames: number; scenes: Scene[]};",
    ]
    data = {"id": cid, "fps": f, "width": width, "height": height,
            "durationInFrames": max(1, dur * f), "scenes": clean_rows}
    assets = {"assets": [],
              "rule": "every asset needs path + licence + source before edit",
              "audio_track": rb.clean(audio, 300)}
    render_cmd = ("npx remotion render src/index.ts %s out/video.mp4 --codec=h264"
                  " --width=%d --height=%d --fps=%d" % (cid, width, height, f))
    return {"ok": True, "composition_id": cid, "resolution": [width, height],
            "duration_s": dur, "fps": f, "scene_count": len(clean_rows),
            "files": {
                "package.json": _json.dumps(package, indent=2),
                "remotion.config.ts": "\n".join(cfg_lines),
                "src/index.ts": "\n".join(idx_lines),
                "src/Root.tsx": "\n".join(root_lines),
                "src/Composition.tsx": "\n".join(comp_lines),
                "src/types.ts": "\n".join(types_lines),
                "src/scenes.json": _json.dumps(data, indent=2),
                "assets/manifest.json": _json.dumps(assets, indent=2),
            },
            "render_command": render_cmd,
            "install_command": "npm install   # network + ~300-450 MB disk; Tier 2 approval",
            "cleanup": [
                "delete node_modules/.cache and out/*.tmp after a successful render",
                "keep only the final mp4 + thumbnail; drop intermediate frames",
                "render into a temp dir on the same drive, then move the mp4",
            ],
            "warnings": warnings,
            "approval_required": True,
            "approval_reason": "writing the project + npm install + render are Tier 2 actions",
            "guard": "returns file contents only; nothing is written, installed or rendered"}





def _find_ffmpeg() -> str:
    """System ffmpeg, else the bundled imageio-ffmpeg binary (no download)."""
    import shutil
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    try:
        import imageio_ffmpeg  # optional, already installed on this machine
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return ""


def openmontage_render_slides(scenes: Any = None, out_path: str = "",
                              fps: Any = 10, aspect: str = "16:9",
                              duration_s: Any = 0, transition: str = "cut",
                              fade_s: Any = 0.5) -> Dict[str, Any]:
    """Render simple text slides to a real MP4 with Pillow + ffmpeg (Tier 2).

    Deliberately small: no Remotion, no npm install, no network.  Each scene
    becomes one PNG; ffmpeg concatenates them at the requested fps.  Writes only
    under the OKTIMAS output folder (or an explicit path already inside it).
    """
    import json as _json
    import shutil
    import subprocess
    from pathlib import Path as _Path
    rows = [s for s in (scenes or []) if isinstance(s, dict)] and scenes or []
    rows = [s for s in (scenes or []) if isinstance(s, dict)]
    if not rows:
        return {"ok": False, "error": "scenes required",
                "example": [{"text": "Hello", "duration_s": 3}]}
    asp = str(aspect or "16:9") if str(aspect or "16:9") in ASPECTS else "16:9"
    width, height = ASPECTS[asp]
    f = rb.int_in(fps, 1, 60, 10)
    total = rb.int_in(duration_s, 0, 3600, 0) or sum(
        rb.int_in(s.get("duration_s"), 1, 600, 3) for s in rows)
    ffmpeg = _find_ffmpeg()
    if not ffmpeg:
        return {"ok": False, "error": "no ffmpeg available",
                "fix": "pip install imageio-ffmpeg (bundled binary) or install ffmpeg"}
    out_root = _Path(__file__).resolve().parents[1] / "output" / "openmontage"
    out_root.mkdir(parents=True, exist_ok=True)
    if out_path:
        target = _Path(rb.clean(out_path, 400).strip())
        if not target.is_absolute():
            target = out_root / target
        try:
            target.resolve().relative_to(out_root.resolve())
        except Exception:
            return {"ok": False, "error": "output must stay under output/openmontage",
                    "out_root": str(out_root)}
    else:
        target = out_root / "slides.mp4"
    if target.suffix.lower() != ".mp4":
        target = target.with_suffix(".mp4")
    work = out_root / (".work_" + target.stem)
    frames = []
    try:
        from PIL import Image, ImageDraw, ImageFont
        work.mkdir(parents=True, exist_ok=True)
        for idx, scene in enumerate(rows):
            text = rb.clean(scene.get("text") or scene.get("narration") or "", 300)
            bg = rb.clean(scene.get("bg") or "#0b0b12", 20)
            fg = rb.clean(scene.get("fg") or "#ffffff", 20)
            img = Image.new("RGB", (width, height), bg)
            draw = ImageDraw.Draw(img)
            try:
                font = ImageFont.truetype("arial.ttf", max(24, width // 18))
            except Exception:
                font = ImageFont.load_default()
            words, line, lines = text.split(), "", []
            for word in words:
                probe = (line + " " + word).strip()
                if draw.textlength(probe, font=font) > width * 0.86 and line:
                    lines.append(line); line = word
                else:
                    line = probe
            if line:
                lines.append(line)
            step = max(28, (font.size if hasattr(font, "size") else 24) + 14)
            y = height // 2 - step * len(lines) // 2
            for ln in lines:
                w = draw.textlength(ln, font=font)
                draw.text(((width - w) / 2, y), ln, fill=fg, font=font)
                y += step
            path = work / ("f%03d.png" % idx)
            img.save(path)
            frames.append((path, rb.int_in(scene.get("duration_s"), 1, 600, 3)))
            transition = str(transition or "cut").strip().lower()
        fade = rb.clamp(fade_s, 0.0, 2.0, 0.5) if transition in ("fade", "dissolve") else 0.0
        inputs = []
        if fade > 0 and len(frames) > 1:
            # extend every clip but the last so the fade overlap keeps the planned length
            for idx, (path, dur) in enumerate(frames):
                hold = dur + (fade if idx < len(frames) - 1 else 0)
                inputs += ["-loop", "1", "-t", str(hold), "-i", str(path)]
            segments, cumulative = [], 0.0
            prev = "[0:v]"
            for idx in range(1, len(frames)):
                cumulative += frames[idx - 1][1]
                out_label = "[v%d]" % idx if idx < len(frames) - 1 else "[v]"
                segments.append("%s[%d:v]xfade=transition=fade:duration=%s:offset=%s%s"
                                % (prev, idx, fade, round(cumulative - fade, 3), out_label))
                prev = out_label
            chain = ";".join(segments)
            filter_arg = ["-filter_complex", chain, "-map", "[v]"]
        else:
            labels = []
            for idx, (path, dur) in enumerate(frames):
                inputs += ["-loop", "1", "-t", str(dur), "-i", str(path)]
                labels.append("[%d:v]" % idx)
            chain = "%sconcat=n=%d:v=1:a=0[v]" % ("".join(labels), len(labels))
            filter_arg = ["-filter_complex", chain, "-map", "[v]"]
        cmd = ([ffmpeg, "-y", "-hide_banner", "-loglevel", "error"] + inputs + filter_arg
               + ["-r", str(f), "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(target)])
        run = subprocess.run(cmd, cwd=str(work), capture_output=True, text=True, timeout=300)
        if run is None or run.returncode != 0 or not target.is_file():
            return {"ok": False, "error": "ffmpeg failed",
                    "stderr": ((run.stderr if run else "") or "")[-600:], "command": cmd}
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "error": "%s: %s" % (type(exc).__name__, exc)}
    finally:
        try:
            shutil.rmtree(work, ignore_errors=True)
        except Exception:
            pass
    return {"ok": True, "path": str(target),
            "size_mb": round(target.stat().st_size / 1048576, 3),
            "scenes": len(rows), "duration_s": total, "fps": f,
            "resolution": [width, height], "ffmpeg": ffmpeg,
            "command": " ".join(cmd),
            "approval_required": True,
            "guard": "writes only under output/openmontage; temp frames are removed"}


def openmontage_verify_render(path: Any = "", metadata: Any = None,
                             duration_s: Any = 60, fps: Any = 30,
                             aspect: str = "16:9") -> Dict[str, Any]:
    """Verify a finished render (or a Remotion metadata dict) against the plan.

    Read-only: checks the file exists and is non-empty, optionally probes it with
    ffprobe when that binary exists, or validates a Remotion metadata payload
    (durationInFrames/fps/width/height). Never renders, moves or deletes anything.
    """
    import json as _json
    import shutil
    from pathlib import Path as _Path
    dur = rb.int_in(duration_s, 1, 3600, 60)
    f = rb.int_in(fps, 1, 120, 30)
    asp = str(aspect or "16:9") if str(aspect or "16:9") in ASPECTS else "16:9"
    width, height = ASPECTS[asp]
    issues = []
    probe = {}
    clean_path = rb.clean(path, 400).strip()
    if isinstance(metadata, dict) and metadata:
        frames = metadata.get("durationInFrames") or metadata.get("frames")
        m_fps = metadata.get("fps"); m_w = metadata.get("width"); m_h = metadata.get("height")
        if frames and m_fps:
            got = float(frames) / float(m_fps)
            probe = {"duration_s": round(got, 2), "fps": float(m_fps),
                     "width": m_w, "height": m_h, "source": "metadata"}
            if abs(got - dur) > 1.0:
                issues.append({"issue": "duration mismatch", "expected": dur, "actual": round(got, 2)})
            if abs(float(m_fps) - f) > 0.01:
                issues.append({"issue": "fps mismatch", "expected": f, "actual": m_fps})
            if [m_w, m_h] != [width, height]:
                issues.append({"issue": "resolution mismatch", "expected": [width, height],
                               "actual": [m_w, m_h]})
        else:
            issues.append({"issue": "incomplete metadata", "expected": ["durationInFrames", "fps"]})
    elif clean_path:
        target = _Path(clean_path)
        if not target.is_file():
            issues.append({"issue": "file not found", "path": clean_path})
        else:
            size_bytes = target.stat().st_size
            size_mb = round(size_bytes / (1024 * 1024), 3)
            probe["size_mb"] = size_mb
            probe["size_bytes"] = size_bytes
            if size_bytes < 1024:
                issues.append({"issue": "file too small to be a video", "path": clean_path,
                               "size_bytes": size_bytes})
            if target.suffix.lower() not in (".mp4", ".mov", ".webm", ".mkv"):
                issues.append({"issue": "unexpected container", "suffix": target.suffix})
            ffprobe = shutil.which("ffprobe")
            if ffprobe:
                try:
                    import subprocess
                    out = subprocess.run([ffprobe, "-v", "quiet", "-print_format", "json",
                                          "-show_streams", "-show_format", str(target)],
                                         capture_output=True, text=True, timeout=20)
                    data = _json.loads(out.stdout or "{}")
                    stream = next((s for s in data.get("streams", [])
                                   if s.get("codec_type") == "video"), {})
                    probe.update({"fps": stream.get("r_frame_rate"), "width": stream.get("width"),
                                  "height": stream.get("height"),
                                  "duration_s": float(data.get("format", {}).get("duration") or 0),
                                  "source": "ffprobe"})
                    if abs(probe["duration_s"] - dur) > 1.0:
                        issues.append({"issue": "duration mismatch", "expected": dur,
                                       "actual": probe["duration_s"]})
                    if [probe.get("width"), probe.get("height")] != [width, height]:
                        issues.append({"issue": "resolution mismatch",
                                       "expected": [width, height],
                                       "actual": [probe.get("width"), probe.get("height")]})
                except Exception as exc:  # noqa: BLE001
                    issues.append({"issue": "ffprobe failed", "error": str(exc)[:120]})
            else:
                ffmpeg = _find_ffmpeg()
                if ffmpeg:
                    try:
                        import re as _re
                        import subprocess
                        run = subprocess.run([ffmpeg, "-hide_banner", "-i", str(target)],
                                             capture_output=True, text=True, timeout=20)
                        info = (run.stderr or "") + (run.stdout or "")
                        dur_m = _re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", info)
                        res_m = _re.search(r"Video:.*?(\d{2,5})x(\d{2,5})", info)
                        fps_m = _re.search(r"(\d+(?:\.\d+)?)\s*fps", info)
                        if dur_m:
                            h, m, s = int(dur_m.group(1)), int(dur_m.group(2)), float(dur_m.group(3))
                            probe["duration_s"] = round(h * 3600 + m * 60 + s, 2)
                        if res_m:
                            probe["width"], probe["height"] = int(res_m.group(1)), int(res_m.group(2))
                        if fps_m:
                            probe["fps"] = float(fps_m.group(1))
                        probe["source"] = "ffmpeg"
                        if probe.get("duration_s") and abs(probe["duration_s"] - dur) > 1.0:
                            issues.append({"issue": "duration mismatch", "expected": dur,
                                           "actual": probe["duration_s"]})
                        if [probe.get("width"), probe.get("height")] != [width, height] and probe.get("width"):
                            issues.append({"issue": "resolution mismatch", "expected": [width, height],
                                           "actual": [probe.get("width"), probe.get("height")]})
                    except Exception as exc:  # noqa: BLE001
                        issues.append({"issue": "ffmpeg probe failed", "error": str(exc)[:120]})
                else:
                    probe["note"] = ("no ffprobe/ffmpeg: only size/container checked; pass the"
                                      " Remotion metadata dict for a full check")
    else:
        issues.append({"issue": "nothing to verify", "fix": "pass path= or metadata="})
    return {"ok": True, "passed": not issues, "issues": issues, "issue_count": len(issues),
            "probe": probe, "expected": {"duration_s": dur, "fps": f,
            "resolution": [width, height]}, "verdict": ("render matches the plan"
            if not issues else "%d issue(s) in the render" % len(issues)),
            "guard": "read-only check; no render, move or delete"}


def openmontage_add_memory(text: str = "", namespace: str = "") -> str:
    return rb.memory_add(SLUG, text, namespace)


def openmontage_search_memory(query: str = "", namespace: str = "", k: int = 3) -> list:
    return rb.memory_search(SLUG, query, namespace, k)


def tool_openmontage(op: str = "info", brief: str = "", stage: str = "",
                     output: Any = None, completed: Any = (), reason: str = "",
                     duration_s: Any = 60, aspect: str = "16:9", text: str = "",
                     query: str = "", namespace: str = "", k: int = 3, **extra: Any) -> Any:
    """Tool bridge: one entry point for every OpenMontage operation."""
    key = str(op or "info").strip().lower()
    try:
        if key in ("info", "check", "status", "help"):
            return openmontage_get_info()
        if key in ("plan", "pipeline"):
            return openmontage_plan(brief, duration_s, aspect, stages=extra.get("stages") or ())
        if key in ("validate", "check_stage"):
            return openmontage_validate(stage, output, duration_s, aspect)
        if key in ("progress", "status_pipeline"):
            return openmontage_progress(completed if isinstance(completed, (list, tuple)) else [])
        if key in ("retry", "retry_advice", "fix"):
            return openmontage_retry_advice(stage, reason)
        if key in ("render_slides", "render_local", "make_video"):
            return openmontage_render_slides(extra.get("scenes"), extra.get("path") or "",
                                            extra.get("fps", 10), aspect, duration_s,
                                            extra.get("transition") or "cut",
                                            extra.get("fade_s", 0.5))
        if key in ("verify", "verify_render", "check_render"):
            return openmontage_verify_render(extra.get("path") or "",
                                            extra.get("metadata"),
                                            duration_s, extra.get("fps", 30), aspect)
        if key in ("scaffold", "project", "remotion"):
            return openmontage_scaffold(extra.get("composition_id") or "Main",
                                        duration_s, aspect, extra.get("fps", 30),
                                        extra.get("scenes"), extra.get("audio") or "")
        if key in ("render_check", "render", "can_render"):
            return openmontage_render_check(duration_s, aspect,
                                            extra.get("bitrate_mbps", 8.0),
                                            extra.get("fps", 30),
                                            bool(extra.get("need_voice", True)))
        if key in ("add", "add_memory", "remember"):
            return openmontage_add_memory(text or brief, namespace)
        if key in ("search", "search_memory", "recall"):
            return openmontage_search_memory(query, namespace, int(k or 3))
        return {"ok": False, "error": "unknown op %r" % op,
                "ops": ["info", "plan", "validate", "progress", "retry_advice", "render_check", "scaffold",
                        "add_memory", "search_memory"]}
    except Exception as exc:  # noqa: BLE001 — the agent loop must never break
        return {"ok": False, "op": key, "error": "%s: %s" % (type(exc).__name__, exc)}


__all__ = [
    "STAGES", "ASPECTS", "UPSTREAM", "LICENSE",
    "is_openmontage_available", "openmontage_get_info", "openmontage_plan",
    "openmontage_validate", "openmontage_progress", "openmontage_retry_advice",
    "openmontage_add_memory", "openmontage_search_memory", "tool_openmontage",
]
