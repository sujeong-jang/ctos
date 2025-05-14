# Clinical Trial Eligibility to SQL Conversion Pipeline

This repository contains a complete pipeline for transforming natural language clinical trial eligibility criteria into structured SQL queries based on the OMOP Common Data Model (CDM).  
The goal is to enable automated cohort definition from free-text eligibility descriptions.

## Overview

The pipeline includes the following stages:

1. **Segmentation** – Splits unstructured eligibility text into individual inclusion and exclusion criteria.
2. **Simplification** – Removes non-essential or vague language for query translation.
3. **Classification** – Categorizes each criterion (e.g., demographic, condition-specific).
4. **Information Extraction and Concept Mapping** – Identifies clinical terms and maps them to standard vocabularies (e.g., SNOMED CT, LOINC, RxNorm).
5. **SQL Generation** – Converts structured terms into OMOP CDM-compatible SQL queries.
6. **Evaluation and Correction** – Automatically checks and improves SQL quality.
7. **SQL Merging** – Combines multiple SQL blocks using logical operators (`INTERSECT`, `UNION`, `NOT IN`).

## 🖼️ Pipeline Diagram

The following image shows the entire pipeline flow:

![Pipeline Diagram](../docs/pipeline.png)

---

## File Structure

```
/ctos
├── README.md                       # Project overview and instructions
├── requirements.txt               # Python dependencies
│
├── docs/                          # Supplementary documents
│   └── pipeline.png               # Pipeline diagram
│
├── data/                          # Data and results
│   ├── input/
│   │   └── ctg_sample.csv         # Sample input file (criteria)
│   └── output/                    # Output folder (final SQL + intermediate steps)
│
├── src/                           # Source code
│   ├── main.py                    # Pipeline entry point
│   ├── segmentation.py
│   ├── simplification.py
│   ├── classification.py
│   ├── info_extraction_concept_mapping.py
│   ├── sql_generation.py
│   ├── evaluation.py
│   ├── sql_merge.py
│   └── example_inputs.py
```

## Example Input

```
Inclusion: Children aged 3 to 12 years diagnosed with acute lymphoblastic leukemia (ALL),
with alanine aminotransferase (ALT) less than 2 times the upper limit of normal.

Exclusion: Prior chemotherapy or radiation within the past 6 months;
diagnosis of another malignancy; pregnancy.
```

## Output

- Final SQL query stored in `final_sql.sql`
- Intermediate pipeline steps stored in `intermediate_results.json`

## Requirements

- Python 3.9+
- OpenAI-compatible `langchain` components
- `pydantic`, `json`, and other standard Python libraries

Install dependencies with:

```bash
pip install -r requirements.txt
```

## How to Run

```bash
python main.py
```

This will execute the full pipeline and generate output files in the working directory.