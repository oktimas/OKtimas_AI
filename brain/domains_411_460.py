"""Domain + op vocabulary for batch #161-#852 — wave 6 (#411-#460).

Wave 6 is the *scientific* layer of Hassan's third list:

    assessment-tool   Otter Grader, Autolab, DOMjudge, DMOJ, CMS, Exercism,
                      freeCodeCamp, Odin Project, OSSU, Tutor-GPT
    bioinformatics    samtools, bcftools, htslib, BWA, minimap2, GATK, STAR,
                      Salmon, kallisto, fastp, MultiQC, DeepVariant, Nextflow,
                      nf-core, Snakemake, Cromwell, Galaxy, Bioconda
    single-cell       Seurat, scvi-tools, CELLxGENE, scGPT
    protein-omics     Evo, Evo 2, Nucleotide Transformer, DNABERT-2, Boltz,
                      Chai-1, RFdiffusion, ProteinMPNN, OpenFold, ColabFold, ESM
    vision-models     OpenCV, Detectron2, MMDetection, MMSegmentation, MMPose,
                      MMOCR, MMPretrain

Merged with `setdefault`; existing `vision`, `ml-training` vocabulary is reused.
"""
from __future__ import annotations

from typing import Dict, List

DOMAIN_OPS: Dict[str, List[str]] = {
    "assessment-tool": ["grader_plan", "contest_policy", "testcase_plan",
                        "rubric_plan"],
    "bioinformatics": ["seq_qc_plan", "alignment_plan", "variant_calling_plan",
                       "rna_quant_plan", "pipeline_resources"],
    "single-cell": ["scrna_plan", "qc_thresholds", "cluster_plan",
                    "annotation_plan"],
    "protein-omics": ["structure_plan", "affinity_plan", "design_plan",
                      "sequence_model_plan"],
    "vision-models": ["detection_plan", "segmentation_plan", "pose_plan",
                      "ocr_plan", "augmentation_plan"],
}

OP_IMPL: Dict[str, str] = {
    # assessment-tool
    "grader_plan": "batch411_impl:grader_plan",
    "contest_policy": "batch411_impl:contest_policy",
    "testcase_plan": "batch411_impl:testcase_plan",
    "rubric_plan": "batch411_impl:rubric_plan",
    # bioinformatics
    "seq_qc_plan": "batch411_impl:seq_qc_plan",
    "alignment_plan": "batch411_impl:alignment_plan",
    "variant_calling_plan": "batch411_impl:variant_calling_plan",
    "rna_quant_plan": "batch411_impl:rna_quant_plan",
    "pipeline_resources": "batch411_impl:pipeline_resources",
    # single-cell
    "scrna_plan": "batch411_impl:scrna_plan",
    "qc_thresholds": "batch411_impl:qc_thresholds",
    "cluster_plan": "batch411_impl:cluster_plan",
    "annotation_plan": "batch411_impl:annotation_plan",
    # protein-omics
    "structure_plan": "batch411_impl:structure_plan",
    "affinity_plan": "batch411_impl:affinity_plan",
    "design_plan": "batch411_impl:design_plan",
    "sequence_model_plan": "batch411_impl:sequence_model_plan",
    # vision-models
    "detection_plan": "batch411_impl:detection_plan",
    "segmentation_plan": "batch411_impl:segmentation_plan",
    "pose_plan": "batch411_impl:pose_plan",
    "ocr_plan": "batch411_impl:ocr_plan",
    "augmentation_plan": "batch411_impl:augmentation_plan",
}

OP_PARAMS: Dict[str, List[str]] = {
    "grader_plan": ["submissions", "tests", "language"],
    "contest_policy": ["teams", "problems", "duration_minutes"],
    "testcase_plan": ["solution", "edge_cases", "time_limit_ms"],
    "rubric_plan": ["criteria", "max_score"],
    "seq_qc_plan": ["reads", "read_length", "quality"],
    "alignment_plan": ["reference_size_mb", "reads", "read_length", "tool"],
    "variant_calling_plan": ["coverage", "samples", "caller"],
    "rna_quant_plan": ["reads", "transcripts", "paired"],
    "pipeline_resources": ["steps", "data_gb", "cpu", "ram_gb"],
    "scrna_plan": ["cells", "genes", "technology"],
    "qc_thresholds": ["cells", "mito_pct", "min_genes"],
    "cluster_plan": ["cells", "genes", "method"],
    "annotation_plan": ["clusters", "markers"],
    "structure_plan": ["sequence_length", "method", "gpu"],
    "affinity_plan": ["ligands", "protein_size", "method"],
    "design_plan": ["target_length", "designs", "method"],
    "sequence_model_plan": ["model", "sequence_length", "task"],
    "detection_plan": ["images", "classes", "resolution", "model"],
    "segmentation_plan": ["images", "classes", "resolution", "model"],
    "pose_plan": ["images", "keypoints", "model"],
    "ocr_plan": ["documents", "languages", "engine"],
    "augmentation_plan": ["dataset_size", "classes", "imbalance"],
}

__all__ = ["DOMAIN_OPS", "OP_IMPL", "OP_PARAMS"]
