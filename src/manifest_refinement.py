"""Post-submission manifest refinement for IU X-Ray downstream development.

Reads the frozen Week 01 manifests (read-only) and produces additive
development manifests with explicit patient-ID documentation, report-level
grouping keys, separated clinical vs. metadata MeSH labels, and conservative
view-position traceability.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Iterable

import pandas as pd

META_MESH_TAGS = frozenset({
    "No Indexing",
    "Technical Quality of Image Unsatisfactory",
})

PATIENT_ID_STATUS = "unavailable_in_source_xml"
SPLIT_GROUP_LEVEL = "report_id"
SPLIT_GROUP_NOTE = "Report-level grouping key; not a verified patient ID"


def split_mesh_labels(raw_labels: object) -> tuple[str, str, bool, bool, bool]:
    """Separate clinical MeSH labels from non-clinical metadata MeSH tags.

    Preserves all original label tokens without dropping any information.
    Returns (clinical_labels, meta_labels, is_no_indexing,
             is_tech_unsatisfactory, is_normal_mesh).
    """
    if pd.isna(raw_labels) or not str(raw_labels).strip():
        return "", "", False, False, False

    tokens = [t.strip() for t in str(raw_labels).split(";") if t.strip()]
    clinical = [t for t in tokens if t not in META_MESH_TAGS]
    meta = [t for t in tokens if t in META_MESH_TAGS]

    is_no_indexing = "No Indexing" in meta
    is_tech_unsatisfactory = "Technical Quality of Image Unsatisfactory" in meta
    is_normal_mesh = len(clinical) == 1 and clinical[0].lower() == "normal"

    return (
        "; ".join(clinical),
        "; ".join(meta),
        is_no_indexing,
        is_tech_unsatisfactory,
        is_normal_mesh,
    )


def classify_caption_view_hint(caption: object) -> str:
    """Classify the study-level view protocol hinted by the caption text."""
    if pd.isna(caption) or not str(caption).strip():
        return "Unknown"

    text = str(caption).lower()
    has_pa = bool(re.search(r"\bpa\b", text))
    has_ap = bool(re.search(r"\bap\b", text))
    has_lat = bool(re.search(r"\blat(?:eral)?\b", text))
    mentions_multi = bool(
        re.search(r"\b(?:2|two)\s*(?:v|view|views|images|xxxx)\b|frontal/lateral", text)
    )

    if has_pa and has_lat:
        return "Study_PA_and_Lateral"
    if has_ap and has_lat:
        return "Study_AP_and_Lateral"
    if mentions_multi:
        return "Study_Multi_View"
    if has_pa and not has_ap and not has_lat:
        return "PA"
    if has_ap and not has_pa and not has_lat:
        return "AP"
    if has_lat and not has_pa and not has_ap:
        return "Lateral_Mention_Only"
    return "Unknown"


def infer_reliable_image_view_position(caption: object, report_image_count: int) -> str:
    """Assign per-image view_position only when unambiguously known.

    In IU X-Ray, `caption` is a study-level string repeated identically across
    all images of a report. Per-image `PA`, `AP`, or `Lateral` is therefore only
    reliable when the report has a single image (`report_image_count == 1`) and
    the caption unambiguously specifies a single view without multi-view phrasing.
    """
    if report_image_count != 1:
        return "Unknown"

    hint = classify_caption_view_hint(caption)
    if hint in {"PA", "AP"}:
        return hint
    if hint == "Lateral_Mention_Only":
        text = str(caption).lower()
        if not re.search(r"\b(?:2|two|and)\b", text):
            return "Lateral"
    return "Unknown"


def _add_common_refinements(df: pd.DataFrame, source_relpath: str) -> pd.DataFrame:
    """Apply shared, non-destructive refinement columns to a manifest copy."""
    out = df.copy()

    out["patient_id_available"] = False
    out["patient_id_status"] = PATIENT_ID_STATUS
    out["split_group_id"] = out["report_id"].astype(str).str.strip()
    out["split_group_level"] = SPLIT_GROUP_LEVEL
    out["split_group_note"] = SPLIT_GROUP_NOTE

    parsed_labels = out["finding_labels"].apply(split_mesh_labels)
    out["clinical_mesh_labels"] = [r[0] for r in parsed_labels]
    out["meta_mesh_labels"] = [r[1] for r in parsed_labels]
    out["is_no_indexing"] = [r[2] for r in parsed_labels]
    out["is_technical_quality_unsatisfactory"] = [r[3] for r in parsed_labels]
    out["is_normal_mesh"] = [r[4] for r in parsed_labels]

    out["source_manifest"] = source_relpath
    return out


def build_dev_manifests(project_root: Path | str = ".") -> tuple[pd.DataFrame, pd.DataFrame]:
    """Build image-level and report-level development manifests from frozen Week 01 CSVs."""
    root = Path(project_root).resolve()
    img_src = root / "outputs" / "final_image_report_manifest.csv"
    rep_src = root / "outputs" / "report_level_manifest.csv"

    img_df = pd.read_csv(img_src)
    rep_df = pd.read_csv(rep_src)

    dev_img = _add_common_refinements(img_df, "outputs/final_image_report_manifest.csv")
    report_img_counts = dev_img.groupby("report_id")["image_id"].transform("nunique")
    dev_img["report_image_count"] = report_img_counts
    dev_img["caption_view_hint"] = dev_img["caption"].apply(classify_caption_view_hint)
    dev_img["view_position"] = [
        infer_reliable_image_view_position(cap, int(cnt))
        for cap, cnt in zip(dev_img["caption"], dev_img["report_image_count"])
    ]

    dev_rep = _add_common_refinements(rep_df, "outputs/report_level_manifest.csv")
    dev_rep["caption_view_hint"] = dev_rep["caption"].apply(classify_caption_view_hint)

    return dev_img, dev_rep


def _verify_label_preservation(df: pd.DataFrame, name: str) -> None:
    """Verify original finding_labels are preserved and losslessly partitioned."""
    for idx, row in df.iterrows():
        orig = [] if pd.isna(row["finding_labels"]) else [
            t.strip() for t in str(row["finding_labels"]).split(";") if t.strip()
        ]
        clin = [] if not str(row["clinical_mesh_labels"]).strip() else [
            t.strip() for t in str(row["clinical_mesh_labels"]).split(";") if t.strip()
        ]
        meta = [] if not str(row["meta_mesh_labels"]).strip() else [
            t.strip() for t in str(row["meta_mesh_labels"]).split(";") if t.strip()
        ]
        if sorted(orig) != sorted(clin + meta):
            raise AssertionError(f"Label partition mismatch in {name} at row {idx}")


def verify_dev_manifests(
    dev_img: pd.DataFrame,
    dev_rep: pd.DataFrame,
    project_root: Path | str = ".",
) -> dict[str, object]:
    """Run integrity checks on generated development manifests."""
    root = Path(project_root).resolve()
    orig_img = pd.read_csv(root / "outputs" / "final_image_report_manifest.csv")
    orig_rep = pd.read_csv(root / "outputs" / "report_level_manifest.csv")

    assert len(dev_img) == len(orig_img) == 7470, f"Unexpected image row count: {len(dev_img)}"
    assert len(dev_rep) == len(orig_rep) == 3851, f"Unexpected report row count: {len(dev_rep)}"

    assert dev_img["finding_labels"].equals(orig_img["finding_labels"]), "Image finding_labels altered"
    assert dev_rep["finding_labels"].equals(orig_rep["finding_labels"]), "Report finding_labels altered"

    _verify_label_preservation(dev_img, "dev_image_report_manifest")
    _verify_label_preservation(dev_rep, "dev_report_level_manifest")

    assert dev_img["patient_id"].isna().all(), "patient_id must remain empty/unavailable"
    assert (~dev_img["patient_id_available"]).all()
    assert (dev_img["split_group_id"] == dev_img["report_id"]).all()
    assert (dev_rep["split_group_id"] == dev_rep["report_id"]).all()
    assert dev_img["split_group_id"].isna().sum() == 0
    assert dev_rep["split_group_id"].nunique() == 3851

    missing_paths = sum(
        1 for p in dev_img["image_path"] if not (root / Path(str(p))).is_file()
    )
    assert missing_paths == 0, f"Missing image paths: {missing_paths}"

    return {
        "image_rows": len(dev_img),
        "report_rows": len(dev_rep),
        "unique_split_group_ids": int(dev_rep["split_group_id"].nunique()),
        "missing_image_paths": missing_paths,
        "view_position_counts": dev_img["view_position"].value_counts().to_dict(),
        "caption_view_hint_counts": dev_img["caption_view_hint"].value_counts().to_dict(),
        "report_no_indexing_count": int(dev_rep["is_no_indexing"].sum()),
        "report_tech_unsatisfactory_count": int(
            dev_rep["is_technical_quality_unsatisfactory"].sum()
        ),
        "report_normal_mesh_count": int(dev_rep["is_normal_mesh"].sum()),
    }


def main(project_root: Path | str = ".") -> None:
    root = Path(project_root).resolve()
    dev_img, dev_rep = build_dev_manifests(root)
    summary = verify_dev_manifests(dev_img, dev_rep, root)

    out_dir = root / "outputs"
    dev_img.to_csv(out_dir / "dev_image_report_manifest.csv", index=False)
    dev_rep.to_csv(out_dir / "dev_report_level_manifest.csv", index=False)

    print("Development manifests written and verified successfully.")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main(".")
