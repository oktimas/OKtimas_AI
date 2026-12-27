"""Wave-6 implementations for batch #161-#852 (#411-#460).

Behind these repos:

  assessment-tool   Otter Grader, Autolab, DOMjudge, DMOJ, CMS, Exercism,
                    freeCodeCamp, Odin Project, OSSU, Tutor-GPT
  bioinformatics    samtools, bcftools, htslib, BWA, minimap2, GATK, STAR,
                    Salmon, kallisto, fastp, MultiQC, DeepVariant, Nextflow,
                    nf-core rnaseq, Snakemake, Cromwell, Galaxy, Bioconda
  single-cell       Seurat, scvi-tools, CELLxGENE, scGPT
  protein-omics     Evo, Evo 2, Nucleotide Transformer, DNABERT-2, Boltz,
                    Chai-1, RFdiffusion, ProteinMPNN, OpenFold, ColabFold, ESM
  vision-models     OpenCV, Detectron2, MMDetection, MMSegmentation, MMPose,
                    MMOCR, MMPretrain

House code, stdlib only, offline.  Nothing reads a FASTQ, trains a model, folds
a protein or renders an image: every op computes a plan or a resource estimate
from numbers the caller supplies.  That keeps the layer deterministic and safe.
"""
from __future__ import annotations

import math
import re
from typing import Any, Dict, List

from brain import repo_bridge as rb


# --------------------------------------------------------------------------- #
# helpers
# --------------------------------------------------------------------------- #
def _as_list(value: Any) -> List[Any]:
    if value is None:
        return []
    if isinstance(value, (list, tuple, set)):
        return list(value)
    if isinstance(value, str):
        text = value.strip()
        if text.startswith("["):
            try:
                import json
                parsed = json.loads(text)
                if isinstance(parsed, list):
                    return parsed
            except Exception:
                pass
        return [text] if text else []
    return [value]


def _num(value: Any, default: float = 0.0) -> float:
    try:
        return float(value)
    except Exception:
        return default


def _int(value: Any, default: int = 0) -> int:
    try:
        return int(value)
    except Exception:
        return default


def _missing(what: str, example: Any) -> Dict[str, Any]:
    return {"ok": False, "error": what + " required", "example": example}


def _round(value: float, digits: int = 2) -> float:
    return round(float(value), digits)


def _human_gb(value: float) -> str:
    if value >= 1024:
        return "%.1f TB" % (value / 1024)
    return "%.1f GB" % value


# =========================================================================== #
# assessment-tool
# =========================================================================== #
def grader_plan(submissions: Any = None, tests: Any = None,
                language: str = "python") -> Dict[str, Any]:
    """Plan an autograder run: isolation, timeouts and partial credit."""
    subs = max(0, _int(submissions if not isinstance(submissions, list) else len(submissions), 0))
    test_list = [t if isinstance(t, dict) else {"name": rb.clean(t, 60)}
                 for t in _as_list(tests)]
    lang = rb.clean(language or "python", 20).lower()
    if subs <= 0:
        return _missing("submissions", {"submissions": 120,
                                        "tests": [{"name": "basic", "weight": 1}],
                                        "language": "python"})
    if not test_list:
        return _missing("tests", {"submissions": 120, "tests": ["basic", "edge"]})
    total_weight = sum(max(0.0, _num(t.get("weight"), 1.0)) for t in test_list)
    runners = {"python": "pytest", "java": "junit", "cpp": "ctest",
               "c": "ctest", "javascript": "jest", "go": "go test"}.get(lang, "custom")
    # a malicious submission must never run on the host: same rules as wave 1
    return {
        "ok": True, "submissions": subs, "tests": len(test_list),
        "language": lang, "runner": runners,
        "total_weight": _round(total_weight, 2),
        "per_test_seconds": 10,
        "estimated_minutes": _round(subs * len(test_list) * 10 / 60.0, 1),
        "isolation": ["run each submission in a throwaway container",
                      "no network during the test",
                      "memory and CPU caps per run",
                      "hard timeout that kills the process tree"],
        "partial_credit": "weight * (passed / total) per criterion",
        "verdict": "grading plan ready"}


def contest_policy(teams: int = 0, problems: int = 0,
                   duration_minutes: int = 0) -> Dict[str, Any]:
    """Plan contest rules: penalty, tie-break, freeze and fairness checks."""
    t = max(0, _int(teams, 0))
    p = max(0, _int(problems, 0))
    dur = max(0, _int(duration_minutes, 0))
    if not (t and p and dur):
        return _missing("teams, problems, duration_minutes",
                        {"teams": 40, "problems": 8, "duration_minutes": 180})
    submissions = t * p
    return {
        "ok": True, "teams": t, "problems": p, "duration_minutes": dur,
        "max_submissions": submissions,
        "scoring": {"per_solved": 100, "wrong_attempt_penalty": 20,
                    "tie_break": "total time of accepted solutions"},
        "freeze": {"starts_after_minutes": int(dur * 0.8),
                   "note": "freeze hides the scoreboard but not the submissions"},
        "fairness": ["same environment for every team",
                     "same time limit per problem",
                     "no language-specific bonus unless stated up front"],
        "verdict": "policy ready"}


def testcase_plan(solution: str = "", edge_cases: Any = None,
                  time_limit_ms: int = 2000) -> Dict[str, Any]:
    """Plan test cases from a solution: the cases that actually catch bugs."""
    text = rb.clean(solution, 20000) or str(solution or "")
    if not text.strip():
        return _missing("solution", {"solution": "def f(n): return n * 2",
                                     "edge_cases": ["0", "negative", "huge"],
                                     "time_limit_ms": 2000})
    limit = max(50, _int(time_limit_ms, 2000))
    declared = [rb.clean(c, 120) for c in _as_list(edge_cases) if rb.clean(c, 120)]
    standard = ["empty or zero", "single element", "maximum size",
                "duplicates", "negative or overflow"]
    covered = [c for c in standard
               if any(rb.jaccard(c, d) > 0.2 for d in declared)]
    missing = [c for c in standard if c not in covered]
    complexity = "O(n)" if re.search(r"\bfor\b", text) else "O(1)"
    if text.count("for ") > 1:
        complexity = "O(n^2) or worse"
    return {"ok": True, "time_limit_ms": limit, "complexity_hint": complexity,
            "planned_cases": declared or standard, "missing_edge_cases": missing,
            "advice": ["one tiny case catches crashes",
                       "one maximum-size case catches timeouts",
                       "one adversarial case catches wrong algorithms"],
            "verdict": "plan ready" if not missing else "add: %s" % ", ".join(missing)}


def rubric_plan(criteria: Any = None, max_score: float = 100.0) -> Dict[str, Any]:
    """Build a rubric that sums to the max score and is usable by a human."""
    rows = [c if isinstance(c, dict) else {"name": rb.clean(c, 60)}
            for c in _as_list(criteria)]
    cap = max(1.0, _num(max_score, 100.0))
    if not rows:
        return _missing("criteria", {"criteria": [{"name": "correctness", "weight": 60},
                                                  {"name": "clarity", "weight": 40}],
                                     "max_score": 100})
    total = sum(max(0.0, _num(r.get("weight"), 0.0)) for r in rows)
    planned, problems = [], []
    if total <= 0:
        problems.append("all weights are zero")
    for row in rows:
        name = rb.clean(row.get("name") or "", 80)
        weight = max(0.0, _num(row.get("weight"), 0.0))
        share = weight / total if total else 0.0
        planned.append({"criterion": name, "weight": weight,
                        "points": _round(share * cap, 2),
                        "levels": ["excellent", "adequate", "missing"]})
    if abs(total - 100.0) > 0.01 and abs(total - cap) > 0.01:
        problems.append("weights sum to %.1f; normalise them to 100 or the max score" % total)
    return {"ok": True, "criteria": planned, "max_score": cap,
            "weight_total": _round(total, 2), "problems": problems,
            "verdict": "rubric ready" if not problems else "%d problem(s)" % len(problems)}


# =========================================================================== #
# bioinformatics
# =========================================================================== #
def seq_qc_plan(reads: float = 0.0, read_length: int = 0,
                quality: float = 0.0) -> Dict[str, Any]:
    """Plan FASTQ QC: what to trim, the thresholds, and the expected output."""
    n = max(0.0, _num(reads, 0.0))
    length = max(0, _int(read_length, 0))
    q = _num(quality, 0.0)
    if n <= 0 or length <= 0:
        return _missing("reads and read_length",
                        {"reads": 20000000, "read_length": 150, "quality": 32})
    total_bases = n * length
    problems = []
    if q and q < 20:
        problems.append("mean quality under Q20: heavy trimming needed")
    if length > 300:
        problems.append("long reads: use a long-read aware aligner")
    return {
        "ok": True, "reads": int(n), "read_length": length,
        "total_bases": int(total_bases),
        "estimated_fastq_gb": _round(total_bases / 1e9 * 0.35, 2),
        "steps": ["fastp: adapter trim + quality filter",
                  "MultiQC: aggregate the QC report",
                  "check duplication and overrepresented sequences",
                  "decide the minimum length after trimming BEFORE alignment"],
        "thresholds": {"min_quality": 20, "min_length_after_trim": 30,
                       "max_adapter_pct": 5},
        "problems": problems,
        "verdict": "QC plan ready" if not problems else "%d warning(s)" % len(problems)}


def alignment_plan(reference_size_mb: float = 0.0, reads: float = 0.0,
                   read_length: int = 0, tool: str = "") -> Dict[str, Any]:
    """Choose an aligner and estimate its resources from real inputs."""
    ref = max(0.0, _num(reference_size_mb, 0.0))
    n = max(0.0, _num(reads, 0.0))
    length = max(0, _int(read_length, 0))
    if ref <= 0 or n <= 0:
        return _missing("reference_size_mb and reads",
                        {"reference_size_mb": 3100, "reads": 50000000,
                         "read_length": 150, "tool": ""})
    hint = rb.clean(tool or "", 30).lower()
    if not hint:
        hint = "minimap2" if length > 300 else "bwa-mem2"
    if hint in ("star", "hisat2") and length > 300:
        problems = ["STAR/HISAT2 are splice-aware short-read aligners"]
    else:
        problems = []
    # BWA-MEM2's index is ~2x the reference; STAR's is ~8x (genome + SA)
    index_multiplier = {"bwa": 2.0, "bwa-mem2": 2.0, "minimap2": 0.5,
                        "star": 8.0, "hisat2": 4.0, "salmon": 1.5,
                        "kallisto": 0.3}.get(hint, 2.0)
    index_gb = ref / 1024.0 * index_multiplier
    alignment_gb = n * length * 2 / 1e9 / 1024.0 * 4     # ~4 bytes per aligned base
    return {
        "ok": True, "tool": hint, "reference_mb": ref, "reads": int(n),
        "index_gb": _round(index_gb, 2),
        "output_bam_gb": _round(alignment_gb, 2),
        "ram_gb": _round(max(8.0, index_gb * 1.2), 1),
        "threads": 16,
        "steps": ["build the index once and keep it",
                  "mark duplicates after alignment",
                  "sort with a bounded memory buffer",
                  "index the BAM before any downstream tool"],
        "problems": problems,
        "verdict": "alignment plan ready" if not problems else "wrong tool for read length"}


def variant_calling_plan(coverage: float = 0.0, samples: int = 0,
                         caller: str = "") -> Dict[str, Any]:
    """Plan variant calling: coverage bar, caller choice, filtering."""
    cov = max(0.0, _num(coverage, 0.0))
    n = max(0, _int(samples, 0))
    if cov <= 0 or n <= 0:
        return _missing("coverage and samples",
                        {"coverage": 30, "samples": 3, "caller": ""})
    hint = rb.clean(caller or "", 30).lower()
    if not hint:
        hint = "deepvariant" if cov >= 30 and n >= 5 else "gatk"
    problems = []
    if cov < 10:
        problems.append("coverage under 10x: germline calls will be unreliable")
    if cov < 30:
        problems.append("coverage under 30x: indels may be missed")
    germline, somatic = cov >= 20, cov >= 60
    return {
        "ok": True, "caller": hint, "coverage": cov, "samples": n,
        "germline_ok": germline, "somatic_ok": somatic,
        "steps": ["call variants per sample",
                  "normalise and split multiallelic sites",
                  "filter with hard thresholds AND the truth set",
                  "check the ti/tv ratio (germline ~2.0-2.1)"],
        "filters": {"min_qual": 20, "min_depth": 10 if cov < 30 else 20,
                    "max_missing": 0.1},
        "problems": problems,
        "verdict": "calling plan ready" if not problems else "%d warning(s)" % len(problems)}


def rna_quant_plan(reads: float = 0.0, transcripts: int = 0,
                   paired: bool = True) -> Dict[str, Any]:
    """Plan RNA quantification: salmon/kallisto resources and the real checks."""
    n = max(0.0, _num(reads, 0.0))
    tx = max(0, _int(transcripts, 0))
    if n <= 0 or tx <= 0:
        return _missing("reads and transcripts",
                        {"reads": 30000000, "transcripts": 200000, "paired": True})
    index_gb = tx * 5000 / 1e9      # salmon index is roughly 5 KB per transcript
    return {
        "ok": True, "reads": int(n), "transcripts": tx, "paired": bool(paired),
        "recommended": "salmon",
        "index_gb": _round(index_gb, 2),
        "ram_gb": max(4.0, _round(index_gb * 2, 1)),
        "steps": ["build the transcriptome index from the same annotation",
                  "quantify with library type auto-detect, then verify it",
                  "check mapping rate above 60%",
                  "aggregate to gene level before differential expression"],
        "checks": ["mapping rate", "library strandedness",
                   "duplication rate", "counts per sample"],
        "verdict": "quant plan ready"}


def pipeline_resources(steps: Any = None, data_gb: float = 0.0,
                       cpu: int = 0, ram_gb: float = 0.0) -> Dict[str, Any]:
    """Fit a pipeline (Nextflow/Snakemake/Cromwell/Galaxy) into real resources."""
    rows = [s if isinstance(s, dict) else {"name": rb.clean(s, 60)}
            for s in _as_list(steps)]
    data = max(0.0, _num(data_gb, 0.0))
    cores = max(1, _int(cpu, 8))
    memory = max(1.0, _num(ram_gb, 32.0))
    if not rows:
        return _missing("steps", {"steps": [{"name": "qc", "cpu": 4, "ram_gb": 8},
                                           {"name": "align", "cpu": 16, "ram_gb": 64}],
                                  "data_gb": 200, "cpu": 32, "ram_gb": 128})
    peak_cpu, peak_ram, needs = 0, 0.0, []
    for row in rows:
        need_cpu = max(1, _int(row.get("cpu"), 4))
        need_ram = max(1.0, _num(row.get("ram_gb"), 8.0))
        peak_cpu = max(peak_cpu, need_cpu)
        peak_ram = max(peak_ram, need_ram)
        needs.append({"step": rb.clean(row.get("name") or "", 60),
                      "cpu": need_cpu, "ram_gb": need_ram})
    fits = peak_cpu <= cores and peak_ram <= memory
    disk = data * 3               # raw + intermediates + output
    return {
        "ok": True, "steps": needs, "data_gb": data,
        "peak_cpu": peak_cpu, "peak_ram_gb": peak_ram,
        "available_cpu": cores, "available_ram_gb": memory,
        "fits": fits,
        "estimated_disk_gb": _round(disk, 1),
        "estimated_disk_human": _human_gb(disk),
        "advice": [] if fits else [
            "reduce the peak step's parallelism" if peak_cpu > cores else "",
            "split the data into batches" if peak_ram > memory else "",
        ],
        "verdict": "fits the machine" if fits else "needs more CPU/RAM or batching",
    }


# =========================================================================== #
# single-cell
# =========================================================================== #
def scrna_plan(cells: float = 0.0, genes: int = 0,
               technology: str = "10x") -> Dict[str, Any]:
    """Plan an scRNA-seq run: matrix size and the standard workflow."""
    n = max(0.0, _num(cells, 0.0))
    g = max(0, _int(genes, 0))
    tech = rb.clean(technology or "10x", 30).lower()
    if n <= 0 or g <= 0:
        return _missing("cells and genes",
                        {"cells": 50000, "genes": 20000, "technology": "10x"})
    # sparse matrix: ~5-10% nonzero, 12 bytes per nonzero (index + value)
    nnz = n * g * 0.06
    sparse_gb = nnz * 12 / 1e9
    dense_gb = n * g * 4 / 1e9
    return {
        "ok": True, "cells": int(n), "genes": g, "technology": tech,
        "sparse_gb": _round(sparse_gb, 2), "dense_gb": _round(dense_gb, 1),
        "recommended_format": "sparse (h5ad / mtx)",
        "steps": ["load into AnnData with the raw counts",
                  "filter cells and genes by QC",
                  "normalise, log1p, select HVGs",
                  "PCA then neighbours then clustering",
                  "annotate clusters with markers and check them"],
        "warnings": (["dense storage would need %.1f GB; keep it sparse" % dense_gb]
                     if dense_gb > sparse_gb * 5 else []),
        "verdict": "sparse plan ready"}


def qc_thresholds(cells: float = 0.0, mito_pct: float = 0.0,
                  min_genes: int = 0) -> Dict[str, Any]:
    """Derive QC thresholds for single-cell data (and explain the trade-off)."""
    n = max(0.0, _num(cells, 0.0))
    mito = _num(mito_pct, 0.0)
    genes = max(0, _int(min_genes, 0))
    if n <= 0:
        return _missing("cells", {"cells": 50000, "mito_pct": 10, "min_genes": 200})
    if genes <= 0:
        genes = 200
    threshold = mito if mito > 0 else 15.0
    return {
        "ok": True, "cells": int(n),
        "thresholds": {"min_genes_per_cell": genes,
                       "max_mito_pct": threshold,
                       "min_cells_per_gene": 3,
                       "max_counts_percentile": 99},
        "expected_retained_pct": 80 if threshold <= 15 else 65,
        "advice": ["loose thresholds keep damaged cells",
                   "tight thresholds bias against metabolically active cells",
                   "always look at the violin plots after filtering"],
        "verdict": "QC thresholds set"}


def cluster_plan(cells: float = 0.0, genes: int = 0,
                 method: str = "") -> Dict[str, Any]:
    """Choose a clustering approach and its parameters for a cell count."""
    n = max(0.0, _num(cells, 0.0))
    g = max(0, _int(genes, 0))
    if n <= 0 or g <= 0:
        return _missing("cells and genes", {"cells": 50000, "genes": 20000})
    hint = rb.clean(method or "", 30).lower()
    if not hint:
        hint = "leiden" if n >= 10000 else "louvain"
    return {
        "ok": True, "cells": int(n), "genes": g, "method": hint,
        "dims_used": 30 if n > 5000 else 15,
        "resolution": 0.8 if n < 100000 else 1.2,
        "neighbours": 15,
        "ram_gb": max(8.0, _round(n * g * 0.06 * 12 / 1e9 * 3, 1)),
        "checks": ["cluster stability under a different seed",
                   "silhouette on the PCA space",
                   "marker genes per cluster make biological sense"],
        "verdict": "clustering plan ready"}


def annotation_plan(clusters: int = 0, markers: Any = None) -> Dict[str, Any]:
    """Plan cluster annotation: which markers separate which cluster."""
    n = max(0, _int(clusters, 0))
    rows = [m if isinstance(m, dict) else {"marker": rb.clean(m, 40)}
            for m in _as_list(markers)]
    if n <= 0:
        return _missing("clusters", {"clusters": 12,
                                     "markers": [{"marker": "CD3D", "cluster": 0}]})
    if not rows:
        return _missing("markers", {"clusters": 12,
                                    "markers": [{"marker": "CD3D", "cluster": 0}]})
    per_cluster: Dict[int, List[str]] = {}
    unassigned = []
    for row in rows:
        marker = rb.clean(row.get("marker") or "", 40)
        if not marker:
            continue
        if "cluster" in row:
            per_cluster.setdefault(_int(row.get("cluster"), -1), []).append(marker)
        else:
            unassigned.append(marker)
    missing = [c for c in range(n) if c not in per_cluster]
    return {"ok": True, "clusters": n, "annotated": len(per_cluster),
            "markers": {str(k): v for k, v in sorted(per_cluster.items())},
            "unassigned_markers": unassigned, "missing_clusters": missing,
            "advice": ["check the marker in the literature, not just the top gene",
                       "a cluster with no specific marker is often doublets or low quality"],
            "verdict": "annotation ready" if not missing else "%d clusters need markers" % len(missing)}


# =========================================================================== #
# protein-omics
# =========================================================================== #
def structure_plan(sequence_length: int = 0, method: str = "",
                   gpu: bool = False) -> Dict[str, Any]:
    """Plan structure prediction (OpenFold/ColabFold/Boltz/Chai-1/ESM)."""
    length = max(0, _int(sequence_length, 0))
    if length <= 0:
        return _missing("sequence_length",
                        {"sequence_length": 400, "method": "colabfold", "gpu": True})
    hint = rb.clean(method or "", 30).lower()
    if not hint:
        hint = "esmfold" if length < 600 else "colabfold"
    # MSA + pair representation memory grows ~quadratically with length
    ram_gb = max(8.0, _round((length / 100.0) ** 2 * 0.8, 1))
    needs_gpu = length > 300 or hint in ("alphafold", "openfold", "boltz", "chai")
    warnings = []
    if length > 1500:
        warnings.append("sequences over 1500 aa usually need chunking")
    if needs_gpu and not gpu:
        warnings.append("no GPU: this will be extremely slow on CPU")
    return {
        "ok": True, "sequence_length": length, "method": hint,
        "needs_gpu": needs_gpu, "estimated_ram_gb": ram_gb,
        "confidence_metric": "pLDDT (per-residue) and PAE (per-pair)",
        "steps": ["build the MSA or use a single-sequence model",
                  "predict and inspect pLDDT per residue",
                  "validate the fold against a known family if possible",
                  "treat low-pLDDT regions as disordered, not as errors"],
        "warnings": warnings,
        "verdict": "structure plan ready" if not warnings else "%d warning(s)" % len(warnings)}


def affinity_plan(ligands: int = 0, protein_size: int = 0,
                  method: str = "") -> Dict[str, Any]:
    """Plan binding-affinity screening: docking vs co-folding cost."""
    n_lig = max(0, _int(ligands, 0))
    size = max(0, _int(protein_size, 0))
    if n_lig <= 0 or size <= 0:
        return _missing("ligands and protein_size",
                        {"ligands": 1000, "protein_size": 350, "method": "boltz"})
    hint = rb.clean(method or "", 30).lower()
    if not hint:
        hint = "docking" if n_lig > 5000 else "cofolding"
    if hint in ("boltz", "chai", "cofolding"):
        seconds_per = max(1.0, size / 100.0 * 20)
        mode = "co-folding"
    else:
        seconds_per = 1.5
        mode = "molecular docking"
    total_hours = n_lig * seconds_per / 3600.0
    return {
        "ok": True, "ligands": n_lig, "protein_size": size, "mode": mode,
        "seconds_per_ligand": _round(seconds_per, 1),
        "estimated_hours": _round(total_hours, 1),
        "advice": ["screen cheaply first, then re-score the top 1% with a better model",
                   "always test a decoy set to estimate the false-positive rate"],
        "verdict": "~%.1f hours" % total_hours}


def design_plan(target_length: int = 0, designs: int = 0,
                method: str = "") -> Dict[str, Any]:
    """Plan protein design runs (RFdiffusion/ProteinMPNN) with real sampling math."""
    length = max(0, _int(target_length, 0))
    n = max(0, _int(designs, 0))
    if length <= 0 or n <= 0:
        return _missing("target_length and designs",
                        {"target_length": 120, "designs": 100, "method": "rfdiffusion"})
    hint = rb.clean(method or "rfdiffusion", 30).lower()
    # diffusion sampling is roughly linear in length
    seconds = 30 + length * 0.8
    return {
        "ok": True, "target_length": length, "designs": n, "method": hint,
        "estimated_hours": _round(n * seconds / 3600.0, 2),
        "pipeline": ["RFdiffusion: generate backbones",
                     "ProteinMPNN: assign sequences to the backbones",
                     "fold the sequences and filter by pLDDT + RMSD",
                     "rank survivors by interface score"],
        "filter_rate": "expect 5-15% to survive folding and self-consistency",
        "verdict": "design plan ready"}


def sequence_model_plan(model: str = "", sequence_length: int = 0,
                        task: str = "") -> Dict[str, Any]:
    """Plan a genomic/protein sequence model run (ESM, Evo, DNABERT-2, NT)."""
    name = rb.clean(model or "", 40).lower()
    length = max(0, _int(sequence_length, 0))
    job = rb.clean(task or "", 40).lower() or "embed"
    if not name or length <= 0:
        return _missing("model and sequence_length",
                        {"model": "esm2", "sequence_length": 1024,
                         "task": "embed"})
    known = {"esm2": {"max_len": 1022, "dim": 1280, "kind": "protein"},
             "esmfold": {"max_len": 1024, "dim": 0, "kind": "protein"},
             "evo": {"max_len": 131072, "dim": 4096, "kind": "dna"},
             "evo2": {"max_len": 1000000, "dim": 4096, "kind": "dna"},
             "dnabert2": {"max_len": 512, "dim": 768, "kind": "dna"},
             "nucleotide-transformer": {"max_len": 1000, "dim": 1280, "kind": "dna"}}
    spec = known.get(name)
    if spec is None:
        return {"ok": False, "error": "unknown sequence model %r" % name,
                "known": sorted(known)}
    warnings = []
    if length > spec["max_len"]:
        warnings.append("input exceeds the model max length: window or chunk it")
    if job not in ("embed", "classify", "generate", "fold", "variant-effect"):
        warnings.append("unrecognised task %r" % job)
    return {"ok": True, "model": name, "task": job,
            "kind": spec["kind"], "max_len": spec["max_len"],
            "embedding_dim": spec["dim"], "windows": math.ceil(length / spec["max_len"]),
            "warnings": warnings,
            "verdict": "run plan ready" if not warnings else "%d warning(s)" % len(warnings)}


# =========================================================================== #
# vision-models
# =========================================================================== #
def detection_plan(images: int = 0, classes: int = 0,
                   resolution: int = 0, model: str = "") -> Dict[str, Any]:
    """Plan an object-detection run: model choice, GPU memory and AP target."""
    n = max(0, _int(images, 0))
    c = max(0, _int(classes, 0))
    res = max(0, _int(resolution, 0))
    if n <= 0 or c <= 0:
        return _missing("images and classes",
                        {"images": 10000, "classes": 80, "resolution": 640,
                         "model": ""})
    if res <= 0:
        res = 640
    hint = rb.clean(model or "", 40).lower()
    if not hint:
        hint = "rt-detr" if n >= 5000 else "yolox"
    # training memory scales with resolution^2 and batch size
    batch = max(1, min(16, int(8 * (640 / res) ** 2)))
    mem_gb = _round((res / 640.0) ** 2 * batch * 2.5, 1)
    return {
        "ok": True, "images": n, "classes": c, "resolution": res, "model": hint,
        "batch_size": batch, "estimated_gpu_gb": mem_gb,
        "target_ap": 0.40 if n < 5000 else 0.50,
        "steps": ["check the label format before training",
                  "start from a pretrained checkpoint",
                  "evaluate with mAP at the same IoU thresholds",
                  "inspect false positives on a fixed sample"],
        "warnings": (["under 1000 images: expect a weak model"] if n < 1000 else []),
        "verdict": "detection plan ready"}


def segmentation_plan(images: int = 0, classes: int = 0,
                      resolution: int = 0, model: str = "") -> Dict[str, Any]:
    """Plan semantic/instance segmentation: memory scales much worse than detection."""
    n = max(0, _int(images, 0))
    c = max(0, _int(classes, 0))
    res = max(0, _int(resolution, 0))
    if n <= 0 or c <= 0:
        return _missing("images and classes",
                        {"images": 5000, "classes": 19, "resolution": 512,
                         "model": "mask2former"})
    if res <= 0:
        res = 512
    hint = rb.clean(model or "mask2former", 40).lower()
    # mask heads multiply memory; crop-based training is the standard fix
    batch = max(1, min(8, int(6 * (512 / res) ** 2)))
    mem_gb = _round((res / 512.0) ** 2 * batch * 4.0, 1)
    return {
        "ok": True, "images": n, "classes": c, "resolution": res, "model": hint,
        "batch_size": batch, "estimated_gpu_gb": mem_gb,
        "recommended_iou": 0.5,
        "steps": ["pixel-accurate labels matter more than the model",
                  "train on crops if the full image does not fit",
                  "evaluate per-class IoU, not only mIoU",
                  "check the edge quality on thin structures"],
        "verdict": "segmentation plan ready"}


def pose_plan(images: int = 0, keypoints: int = 0, model: str = "") -> Dict[str, Any]:
    """Plan keypoint/pose estimation (MMPose/HRNet-style)."""
    n = max(0, _int(images, 0))
    k = max(0, _int(keypoints, 0))
    if n <= 0 or k <= 0:
        return _missing("images and keypoints",
                        {"images": 20000, "keypoints": 17, "model": "hrnet"})
    hint = rb.clean(model or "hrnet", 40).lower()
    return {
        "ok": True, "images": n, "keypoints": k, "model": hint,
        "metrics": ["PCK@0.2", "OKS-based AP", "per-keypoint error"],
        "steps": ["fix the keypoint definition in writing first",
                  "check the flip augmentation maps left/right correctly",
                  "evaluate per keypoint; hands and faces are hardest"],
        "verdict": "pose plan ready"}


def ocr_plan(documents: int = 0, languages: Any = None,
             engine: str = "") -> Dict[str, Any]:
    """Plan OCR (EasyOCR/docTR/Tesseract style) with a real accuracy expectation."""
    n = max(0, _int(documents, 0))
    langs = [rb.clean(l, 10) for l in _as_list(languages) if rb.clean(l, 10)]
    if n <= 0:
        return _missing("documents", {"documents": 500,
                                      "languages": ["en", "ur"], "engine": "easyocr"})
    hint = rb.clean(engine or "", 30).lower() or "easyocr"
    multilingual = len(langs) > 1
    return {
        "ok": True, "documents": n, "languages": langs or ["en"], "engine": hint,
        "estimated_accuracy": 0.95 if not multilingual else 0.88,
        "steps": ["deskew and denoise before OCR",
                  "detect the text regions, then recognise each region",
                  "always keep the bounding boxes for verification",
                  "measure character error rate on a labelled sample"],
        "warnings": (["multilingual documents need a per-language model"]
                     if multilingual else []),
        "verdict": "OCR plan ready"}


def augmentation_plan(dataset_size: int = 0, classes: int = 0,
                      imbalance: float = 1.0) -> Dict[str, Any]:
    """Plan augmentation to handle small data and class imbalance."""
    n = max(0, _int(dataset_size, 0))
    c = max(0, _int(classes, 0))
    ratio = max(1.0, _num(imbalance, 1.0))
    if n <= 0 or c <= 0:
        return _missing("dataset_size and classes",
                        {"dataset_size": 5000, "classes": 10, "imbalance": 8.0})
    per_class = n // c
    steps = ["random crop and flip (safe for most domains)",
             "colour jitter only if colour is not the label",
             "mosaic/mixup for detection, carefully",
             "test-time augmentation at inference"]
    warnings = []
    if per_class < 100:
        warnings.append("under 100 images per class: augmentation alone will not fix it")
    if ratio > 5:
        warnings.append("imbalance ratio %.1f: use weighted sampling or focal loss" % ratio)
    return {
        "ok": True, "dataset_size": n, "classes": c,
        "images_per_class": per_class, "imbalance_ratio": ratio,
        "steps": steps, "warnings": warnings,
        "verdict": "augmentation plan ready" if not warnings else "%d warning(s)" % len(warnings)}


__all__ = [
    "grader_plan", "contest_policy", "testcase_plan", "rubric_plan",
    "seq_qc_plan", "alignment_plan", "variant_calling_plan", "rna_quant_plan",
    "pipeline_resources",
    "scrna_plan", "qc_thresholds", "cluster_plan", "annotation_plan",
    "structure_plan", "affinity_plan", "design_plan", "sequence_model_plan",
    "detection_plan", "segmentation_plan", "pose_plan", "ocr_plan",
    "augmentation_plan",
]
