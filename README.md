# IU Chest X-Ray Metadata Extraction and Dataset Audit

## Overview
This project focuses on extracting structured metadata from the Indiana University (IU) Chest X-Ray dataset and validating image-report associations using Python.

## Dataset
- **Name:** Indiana University Chest X-Ray Collection (IU X-Ray)
- **Modality:** Chest X-Ray
- **XML reports:** 3,955
- **Image-report associations:** 7,470
- **Unique images:** 7,470

**Source:** [OpenI – Indiana University Chest X-Ray Collection](https://openi.nlm.nih.gov/)

The dataset is not included in this repository. Obtain it from its original source and follow its applicable licensing terms.

## Implementation
- XML metadata extraction using Python and lxml.
- Image-report matching and manifest generation.
- Identifier and licence metadata auditing.
- Report-level dataset preparation.
- Findings and Impression text analysis.
- MeSH label-frequency analysis.
- Image integrity and quality validation.
- Dataset readiness reporting.

## Key Results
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

## Project Structure
```text
IU_XRay_Project/
├── notebooks/
│   ├── 01_dataset_exploration.ipynb
│   └── 02_metadata_extraction_and_audit.ipynb
├── outputs/
├── README.md
├── requirements.txt
└── .gitignore
```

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
1. Obtain the dataset from OpenI.
2. Place the downloaded files in the expected local `data/` directory.
3. Update the project path in the notebook configuration if necessary.
4. Run `01_dataset_exploration.ipynb`.
5. Run `02_metadata_extraction_and_audit.ipynb`.
6. Check the generated CSV files in `outputs/`.

## Limitations
- Patient IDs and study IDs are unavailable in the extracted XML metadata.
- Some report text contains `XXXX` anonymization placeholders.
- This project performs metadata extraction and dataset quality auditing; it is not a diagnostic AI system.

## Licence and Usage
The source XML records declare CC BY-NC-ND 4.0 licensing metadata. Refer to the original dataset and its applicable licence terms before reusing or redistributing any dataset content or derived material.

This repository documents the internship implementation. Its code and documentation should not be interpreted as changing the source dataset's licence.
