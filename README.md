# AI-Based Medical Image Analysis and Clinical Report Generation System

## Overview

This project focuses on preparing and analyzing the Indiana University (IU) Chest X-Ray dataset for an AI-based medical image analysis and clinical report generation system.

The initial implementation covers dataset exploration, XML metadata extraction, image-report association auditing, and chest X-ray image preprocessing.

The project is being developed in stages, with dataset preparation and preprocessing completed before proceeding to model development.

## Dataset

- **Name:** Indiana University Chest X-Ray Collection (IU X-Ray)
- **Modality:** Chest X-Ray
- **XML reports:** 3,955
- **Image-report associations:** 7,470
- **Unique images:** 7,470
- **Image format:** PNG

**Dataset source:** [OpenI – Indiana University Chest X-Ray Collection](https://openi.nlm.nih.gov/)

The original dataset is not included in this repository. Obtain it from its original source and follow the applicable licensing terms.

## Project Implementation

### Week 01 — Dataset Exploration and Metadata Audit

- XML metadata extraction using Python and lxml.
- Image-report matching and manifest generation.
- Identifier and license metadata auditing.
- Report-level dataset preparation.
- Findings and Impression text analysis.
- MeSH label-frequency analysis.
- Image integrity and quality validation.
- Dataset readiness reporting.
- Image-report association auditing.

### Week 02 — Chest X-Ray Image Preprocessing

- Image loading and integrity checking.
- EXIF orientation correction.
- Grayscale conversion.
- Brightness, contrast, and gamma transformations.
- Aspect-ratio-preserving image resizing.
- Center padding to a fixed image size.
- LANCZOS interpolation.
- Conversion to float32 NumPy arrays.
- Pixel intensity normalization to the [0, 1] range.
- Full-dataset preprocessing validation.
- Preprocessing configuration and reproducibility checks.
- Image resolution and intensity transformation experiments.

## Key Results

### Week 01 — Dataset Audit

| Metric | Result |
|---|---:|
| XML reports parsed | 3,955 |
| Reports with image references | 3,851 |
| Image-report associations | 7,470 |
| Unique images | 7,470 |
| Missing image files | 0 |
| Corrupted images | 0 |
| Usable text reports | 3,826 |
| Complete text reports | 3,331 |

### Week 02 — Image Preprocessing

| Metric | Result |
|---|---:|
| Total images processed | 7,470 |
| Successfully processed | 7,470 |
| Failed images | 0 |
| Processing success rate | 100% |
| Output dimensions | 256 × 256 |
| Color mode | Grayscale |
| Output data type | float32 |
| Normalized pixel range | [0, 1] |

**Note:** The 256 × 256 resolution is the current engineering baseline. The validation results establish technical preprocessing consistency, not clinical superiority or diagnostic suitability.

## Project Structure

```text
IU_XRay_Project/
│
├── README.md
├── requirements.txt
├── .gitignore
├── preprocessing_config.json
│
├── data/
│   ├── images/                 # Original dataset images (local only)
│   └── reports/
│       └── ecgen-radiology/    # Original XML reports (local only)
│
├── notebooks/
│   ├── 01_dataset_exploration.ipynb
│   ├── 02_metadata_extraction_and_audit.ipynb
│   └── Week_02_Image_Preprocessing_Final.ipynb
│
├── src/
│   ├── __init__.py
│   ├── manifest_refinement.py
│   └── preprocessing.py
│
└── outputs/
    ├── audit_summary.csv
    ├── dataset_readiness_report.csv
    ├── final_quality_summary.csv
    ├── licence_summary.csv
    ├── mesh_label_frequency.csv
    ├── dev_image_report_manifest.csv
    ├── dev_report_level_manifest.csv
    └── [Week 02 generated outputs]
```

The structure above describes the intended repository organization. Include only output files that have actually been generated and verified.

## Requirements

- Python 3.10 or later
- Jupyter Notebook
- pandas
- NumPy
- Matplotlib
- Pillow
- lxml

Install dependencies:

```bash
pip install -r requirements.txt
```

## Execution

1. Clone this repository.
2. Obtain the IU Chest X-Ray dataset from OpenI.
3. Place the original images in `data/images/`.
4. Place the XML reports in `data/reports/ecgen-radiology/`.
5. Install the required Python dependencies.
6. Run `01_dataset_exploration.ipynb`.
7. Run `02_metadata_extraction_and_audit.ipynb`.
8. Run `Week_02_Image_Preprocessing_Final.ipynb`.
9. Review the generated manifests, preprocessing configuration, and validation results in `outputs/`.

Update any project-specific paths in the notebooks if necessary.

## Limitations

- Patient IDs are unavailable in the extracted XML metadata.
- Study IDs are not populated for the paired reports in the current extracted metadata.
- Report-level grouping is used as a fallback grouping identifier; it must not be interpreted as verified patient-level grouping.
- Some report text contains `XXXX` anonymization placeholders.
- Findings labels are based on extracted metadata and are not a complete clinically validated annotation set.
- Preprocessing validation does not establish clinical diagnostic performance.
- Model training, evaluation, and clinical report generation require further development.

## License and Usage

The source XML records declare CC BY-NC-ND 4.0 licensing metadata. Refer to the original dataset source and its applicable license terms before reusing or redistributing dataset content or derived material.

The dataset is not redistributed through this repository. The repository documents the implementation and does not change the original dataset's licensing conditions.
