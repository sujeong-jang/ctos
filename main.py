# === Import modular pipeline steps ===
from src.segmentation import criteria_segmentation
from src.classification import classify_criteria
from src.filtering import remove_criteria
from src.simplification import simplify_criteria
from src.info_extraction_concept_mapping import extract_information
from src.sql_generation import generate_sql_queries
from src.evaluation import evaluate_sql_queries
from src.sql_merge import merge_sql_with_gpt

from dotenv import load_dotenv
import os
import json

load_dotenv()
openai_api_key = os.getenv("OPENAI_API_KEY")

# Set default output directory
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "../data/output")
os.makedirs(OUTPUT_DIR, exist_ok=True)


def run_pipeline(eligibility_text: str, categories_to_filter: list, config=None) -> str:
    # Step 1: Segment raw text into individual criteria
    segmented = criteria_segmentation(criteria_text=eligibility_text, config=config)

    # Step 2: Classify each criterion into a predefined category
    classified = classify_criteria(segmented, config=config)

    # Step 3: Remove non-relevant criteria (e.g., consent-related)
    filtered = remove_criteria(classified, categories_to_filter)

    # Step 4: Simplify the criteria for database-level interpretation
    simplified = simplify_criteria(filtered, config=config)

    # Step 5: Extract structured clinical information (OMOP-ready fields)
    extracted_info = extract_information(simplified, config=config)

    # Step 6: Generate SQL based on simplified criteria and structured info
    sql_generated = generate_sql_queries(extracted_info, config=config)

    # Step 7: Evaluate SQL correctness and apply corrections if needed
    sql_evaluated = evaluate_sql_queries(sql_generated, config=config)

    # Step 8: Merge evaluated SQL queries into a final executable query
    final_sql = merge_sql_with_gpt(sql_evaluated, config=config)


    return final_sql, {
        "segmented": segmented,
        "simplified": simplified,
        "classified": classified,
        "extracted": extracted_info,
        "generated_sqls": sql_generated,
        "evaluated_sqls": sql_evaluated
    }


if __name__ == "__main__":
    # === Example input (used for reproducibility) ===
    example_criteria_text = """
    - Patients aged 18 to 65 years
    - Diagnosed with type 2 diabetes within the past 5 years
    - Must be willing to sign informed consent
    - Exclude those with history of severe hypoglycemia
    """

    # Categories to exclude based on classification step
    categories_to_exclude = [
        'Study Commitment', 'Consent and Comprehension', 'Location and Accessibility',
        'Behavioral and Lifestyle', 'Participant Relationship', 'Regulatory and Ethical'
    ]

    # Run the pipeline and print final SQL
    config = {"openai_api_key": openai_api_key}

    sql_result, intermediate_outputs = run_pipeline(example_criteria_text, categories_to_exclude, config=config)
    print("\nFinal SQL Query:\n")
    print(sql_result)

    # Save SQL to file
    with open("data/output/final_sql.sql", "w") as f:
        f.write(sql_result or "")

    # Save intermediate outputs for reproducibility or debugging
    with open("data/output/intermediate_results.json", "w") as f:
        json.dump(intermediate_outputs, f, indent=2)