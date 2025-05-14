# main.py

import json
from src.segmentation import criteria_segmentation
from src.simplification import simplify_criteria
from src.classification import classify_criteria
from src.info_extraction_concept_mapping import extract_information
from src.sql_generation import generate_sql_queries
from src.evaluation import evaluate_sql_queries
from src.sql_merge import merge_sql_rowwise_clean


def run_pipeline(criteria_text: str, config=None) -> str:
    print("Step 1: Segmenting criteria...")
    segmented = criteria_segmentation(criteria_text, config=config)

    print("Step 2: Simplifying criteria...")
    simplified = simplify_criteria(segmented, config=config)

    print("Step 3: Classifying criteria...")
    classified = classify_criteria(simplified, config=config)

    print("Step 4: Extracting and mapping concepts...")
    extracted = extract_information(classified, config=config)

    print("Step 5: Generating SQL queries...")
    generated_sqls = generate_sql_queries(extracted, config=config)

    print("Step 6: Evaluating SQL queries...")
    evaluated_sqls = evaluate_sql_queries(generated_sqls, config=config)

    print("Step 7: Merging final SQL...")
    final_sql = merge_sql_rowwise_clean(evaluated_sqls)

    print("Pipeline completed.")
    return final_sql, {
        "segmented": segmented,
        "simplified": simplified,
        "classified": classified,
        "extracted": extracted,
        "generated_sqls": generated_sqls,
        "evaluated_sqls": evaluated_sqls
    }


if __name__ == "__main__":
    # Example input (can be replaced with other criteria)
    example_text = """
    Inclusion: Children aged 3 to 12 years diagnosed with acute lymphoblastic leukemia (ALL),
    with alanine aminotransferase (ALT) less than 2 times the upper limit of normal.

    Exclusion: Prior treatment with chemotherapy or radiation within the past 6 months;
    diagnosis of another malignancy; pregnancy.
    """

    final_sql, intermediate_outputs = run_pipeline(example_text)

    # Print to console
    print("\nFinal Merged SQL:")
    print("=================")
    print(final_sql)

    # Save SQL to file
    with open("final_sql.sql", "w") as f:
        f.write(final_sql or "")

    # Save intermediate outputs for reproducibility or debugging
    with open("intermediate_results.json", "w") as f:
        json.dump(intermediate_outputs, f, indent=2)
