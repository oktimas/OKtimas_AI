"""Curated spec table for batch #161-#852 — wave 6 (#411-#460).

Autograding/judges, bioinformatics pipelines, single-cell, protein/omics models
and computer-vision toolkits.  Same rules as earlier waves.
"""
from __future__ import annotations

from typing import Dict, List, Tuple

BATCH_SPECS: Dict[int, Tuple[str, str, str, List[str]]] = {
    # ---- assessment-tool ------------------------------------------------ #
    411: ("Otter Grader", "assessment-tool",
          "Autogrades Jupyter notebook assignments with hidden tests and "
          "per-question scoring.",
          ["grader_plan", "rubric_plan"]),
    412: ("Autolab", "assessment-tool",
          "Course management and autograding platform with scoreboards and "
          "per-assessment autograders.",
          ["grader_plan", "contest_policy"]),
    413: ("DOMjudge", "assessment-tool",
          "Programming contest judge with sandboxed submissions and live "
          "scoreboard.",
          ["contest_policy", "testcase_plan"]),
    414: ("DMOJ", "assessment-tool",
          "Online judge platform with per-problem time and memory limits.",
          ["contest_policy", "testcase_plan"]),
    415: ("CMS Contest System", "assessment-tool",
          "Contest management system for IOI-style competitions.",
          ["contest_policy", "testcase_plan"]),
    416: ("Exercism", "assessment-tool",
          "Practice platform with mentored exercises and automated test suites.",
          ["grader_plan", "testcase_plan"]),
    417: ("freeCodeCamp", "assessment-tool",
          "Curriculum platform with project-based certifications and browser "
          "tests.",
          ["rubric_plan", "testcase_plan"]),
    418: ("The Odin Project", "assessment-tool",
          "Open curriculum for full-stack development with project checkpoints.",
          ["rubric_plan", "contest_policy"]),
    419: ("OSSU Computer Science", "assessment-tool",
          "Self-study computer-science curriculum built from open courses.",
          ["rubric_plan", "contest_policy"]),
    420: ("Tutor-GPT", "assessment-tool",
          "LLM tutor with memory that adapts explanations to a student's "
          "history.",
          ["rubric_plan", "grader_plan"]),
    # ---- bioinformatics -------------------------------------------------- #
    421: ("samtools", "bioinformatics",
          "Reads and writes SAM/BAM/CRAM alignment files: sort, index, view, "
          "flagstat.",
          ["alignment_plan", "seq_qc_plan"]),
    422: ("bcftools", "bioinformatics",
          "VCF/BCF manipulation: call, filter, merge and annotate variants.",
          ["variant_calling_plan", "seq_qc_plan"]),
    423: ("htslib", "bioinformatics",
          "C library for HTS file formats that samtools and bcftools build on.",
          ["alignment_plan", "pipeline_resources"]),
    424: ("BWA", "bioinformatics",
          "Short-read aligner using the Burrows-Wheeler transform.",
          ["alignment_plan"]),
    425: ("minimap2", "bioinformatics",
          "Versatile aligner for long reads and assembly mapping.",
          ["alignment_plan"]),
    426: ("GATK", "bioinformatics",
          "Best-practice variant discovery toolkit for germline and somatic "
          "calls.",
          ["variant_calling_plan", "pipeline_resources"]),
    427: ("STAR", "bioinformatics",
          "Splice-aware RNA-seq aligner with fast genome indexing.",
          ["alignment_plan", "rna_quant_plan"]),
    428: ("Salmon", "bioinformatics",
          "Transcript quantification from RNA-seq without full alignment.",
          ["rna_quant_plan"]),
    429: ("kallisto", "bioinformatics",
          "Fast pseudo-alignment for transcript abundance estimation.",
          ["rna_quant_plan"]),
    430: ("fastp", "bioinformatics",
          "All-in-one FASTQ preprocessor: adapter trim, quality filter, QC "
          "report.",
          ["seq_qc_plan"]),
    431: ("MultiQC", "bioinformatics",
          "Aggregates many bioinformatics tool reports into one QC summary.",
          ["seq_qc_plan", "pipeline_resources"]),
    432: ("DeepVariant", "bioinformatics",
          "Deep-learning variant caller that turns pileups into images.",
          ["variant_calling_plan"]),
    433: ("Nextflow", "bioinformatics",
          "Dataflow workflow engine for reproducible pipelines across "
          "executors.",
          ["pipeline_resources"]),
    434: ("nf-core RNA-seq", "bioinformatics",
          "Community-curated RNA-seq pipeline built on Nextflow.",
          ["pipeline_resources", "rna_quant_plan"]),
    435: ("Snakemake", "bioinformatics",
          "Rule-based workflow engine with file-target dependency resolution.",
          ["pipeline_resources"]),
    436: ("Cromwell", "bioinformatics",
          "WDL workflow execution engine used by GATK best practices.",
          ["pipeline_resources"]),
    437: ("Galaxy", "bioinformatics",
          "Web platform for running bioinformatics tools without code.",
          ["pipeline_resources", "seq_qc_plan"]),
    438: ("Bioconda Recipes", "bioinformatics",
          "Conda recipe collection for installing bioinformatics tools.",
          ["pipeline_resources"]),
    # ---- single-cell ----------------------------------------------------- #
    439: ("Seurat", "single-cell",
          "R toolkit for single-cell RNA-seq analysis: QC, clustering and "
          "markers.",
          ["scrna_plan", "qc_thresholds"]),
    440: ("scvi-tools", "single-cell",
          "Probabilistic models for single-cell data: integration, "
          "denoising, annotation.",
          ["scrna_plan", "cluster_plan"]),
    441: ("CELLxGENE", "single-cell",
          "Portal and schema for publishing single-cell datasets "
          "consistently.",
          ["scrna_plan", "annotation_plan"]),
    442: ("scGPT", "single-cell",
          "Transformer foundation model for single-cell biology across tasks.",
          ["annotation_plan", "sequence_model_plan"]),
    # ---- protein-omics --------------------------------------------------- #
    443: ("Evo", "protein-omics",
          "Genomic foundation model that models DNA at long context.",
          ["sequence_model_plan"]),
    444: ("Evo 2", "protein-omics",
          "Long-context genomic foundation model covering all domains of life.",
          ["sequence_model_plan"]),
    445: ("Nucleotide Transformer", "protein-omics",
          "DNA language model trained across many genomes for sequence tasks.",
          ["sequence_model_plan"]),
    446: ("DNABERT-2", "protein-omics",
          "Genome language model with byte-pair encoding across species.",
          ["sequence_model_plan"]),
    447: ("Boltz", "protein-omics",
          "Open binding-structure prediction model for proteins and ligands.",
          ["structure_plan", "affinity_plan"]),
    448: ("Chai-1", "protein-omics",
          "Foundation model for biomolecular structure prediction.",
          ["structure_plan", "affinity_plan"]),
    449: ("RFdiffusion", "protein-omics",
          "Diffusion model that generates protein backbones for design.",
          ["design_plan"]),
    450: ("ProteinMPNN", "protein-omics",
          "Message-passing network that assigns sequences to a protein "
          "backbone.",
          ["design_plan", "sequence_model_plan"]),
    451: ("OpenFold", "protein-omics",
          "Trainable open-source reproduction of AlphaFold2.",
          ["structure_plan"]),
    452: ("ColabFold", "protein-omics",
          "Fast AlphaFold2/ESMFold pipeline with MMseqs2 MSAs.",
          ["structure_plan"]),
    453: ("ESM", "protein-omics",
          "Protein language models for embeddings, folding and variants.",
          ["sequence_model_plan", "structure_plan"]),
    # ---- vision-models --------------------------------------------------- #
    454: ("OpenCV", "vision-models",
          "Classical computer-vision library: filtering, features, geometry.",
          ["detection_plan", "augmentation_plan"]),
    455: ("Detectron2", "vision-models",
          "Detection and segmentation framework from Facebook AI.",
          ["detection_plan", "segmentation_plan"]),
    456: ("MMDetection", "vision-models",
          "OpenMMLab detection toolbox with a large model zoo.",
          ["detection_plan"]),
    457: ("MMSegmentation", "vision-models",
          "OpenMMLab semantic segmentation toolbox.",
          ["segmentation_plan"]),
    458: ("MMPose", "vision-models",
          "OpenMMLab pose estimation toolbox with keypoint models.",
          ["pose_plan"]),
    459: ("MMOCR", "vision-models",
          "OpenMMLab OCR toolbox: detection, recognition and key information.",
          ["ocr_plan"]),
    460: ("MMPretrain", "vision-models",
          "OpenMMLab pretraining toolbox with strong classification "
          "baselines.",
          ["augmentation_plan", "detection_plan"]),
}

DONE_WAVES: Tuple[int, ...] = (1, 2, 3, 4, 5, 6)
WAVE_RANGES: Dict[int, Tuple[int, int]] = {
    1: (161, 210), 2: (211, 260), 3: (261, 310),
    4: (311, 360), 5: (361, 410), 6: (411, 460),
}


def wave_rows(wave: int) -> List[int]:
    lo, hi = WAVE_RANGES.get(wave, (0, -1))
    return [n for n in sorted(BATCH_SPECS) if lo <= n <= hi]


def covered_numbers() -> List[int]:
    return sorted(BATCH_SPECS)


def curated_slugs() -> List[str]:
    from brain import user_batch_161_852 as ub
    by_num = ub.by_num()
    return [by_num[n]["slug"] for n in sorted(BATCH_SPECS) if n in by_num]


__all__ = ["BATCH_SPECS", "DONE_WAVES", "WAVE_RANGES", "wave_rows",
           "covered_numbers", "curated_slugs"]
