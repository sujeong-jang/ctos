#evaluation.py
from pydantic import BaseModel
from typing import Literal, Dict, Any, List
from langchain.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
from langchain_core.output_parsers import JsonOutputParser

from src.example_inputs import (
    evaluation_criterion_example1,
    original_sql_example1,
    corrected_sql_example1,
    evaluation_criterion_example2,
    original_sql_example2,
    corrected_sql_example2
)

# 출력 형식 정의
def get_evaluation_format_instruction():
    class Criterion(BaseModel):
        simplified_criterion: str
        original_sql: str
        corrected_sql: str
        reason: str
        is_modified: Literal["Yes", "No"]

    parser = JsonOutputParser(pydantic_object=Criterion)
    return parser, parser.get_format_instructions()

# SQL을 평가하고 수정 여부 판단
def evaluate_single_query(
    simplified_criterion: str,
    original_sql: str,
    config=None,
    max_retries: int = 3
    ) -> Dict[str, Any]:
    parser, format_instruction = get_evaluation_format_instruction()

    prompt = PromptTemplate(
        template="""
        You are a clinical informatics and OMOP-CDM expert.
        You specialize in verifying whether SQL queries accurately implement clinical eligibility criteria using OMOP-CDM conventions and best practices.

        ## Task
        - If the SQL is correct, return it unchanged and specify "is_modified": "No".
        - If the SQL needs improvement or correction, return the updated SQL, explain the reason, and set "is_modified": "Yes".

        ## Instructions
        - The SQL must use standard OMOP-CDM tables such as condition_occurrence, measurement, observation, drug_exposure, procedure_occurrence, visit_occurrence, person, and concept.
        - When referencing clinical concepts:
        - Ensure that the concept table is properly joined using concept_id.
        - Use concept_code and vocabulary_id to identify the correct clinical term.
        - If a parent concept is referenced, descendant concepts must be included using the concept_ancestor table.
        - All date-based conditions (e.g., condition_start_date, measurement_date) must fall within the person’s observation_period.
        - For measurement values:
        - value_as_number must be properly constrained.
        - unit_concept_id should be checked for correctness or consistency.
        - For negation or absence logic, use NOT EXISTS or LEFT JOIN ... IS NULL as appropriate.
        - Use INTERSECT to combine inclusion criteria (AND logic), UNION to combine multiple exclusion criteria (OR logic), and EXCEPT or NOT IN to exclude patients meeting exclusion criteria.
        - The SELECT clause must only return DISTINCT person_id. No other fields are allowed.
        - If the SQL correctly implements the criterion, return the original SQL without changes and mark "is_modified": "No".
        - If the SQL requires improvement or correction, return the corrected version and provide a clear explanation in the "reason" field, along with "is_modified": "Yes".
        - Always include all required fields in the output: simplified_criterion, original_sql, corrected_sql, reason, and is_modified.
        - Do not leave any field empty. For example, if no correction is needed, still provide a reason such as "SQL already correct.".
        - Only return the JSON object as output.

        {format_instructions}

        Criterion (example1): {evaluation_criterion_example1}
        Original SQL (example1): {original_sql_example1}
        Corrected SQL (example1): {corrected_sql_example1}

        Criterion (example2): {evaluation_criterion_example2}
        Original SQL (example2): {original_sql_example2}
        Corrected SQL (example2): {corrected_sql_example2}

        Criterion: {criterion}
        Original SQL: {original_sql}
        Corrected SQL:

        """,
        input_variables=[
            "criterion", "original_sql",
            "evaluation_criterion_example1", "original_sql_example1", "corrected_sql_example1",
            "evaluation_criterion_example2", "original_sql_example2", "corrected_sql_example2"
        ],
        partial_variables={"format_instructions": format_instruction},
    )

    openai_api_key = (config or {}).get("openai_api_key")
    if not openai_api_key:
        raise ValueError("OPENAI_API_KEY not found in config or environment.")

    model = ChatOpenAI(model_name="gpt-4", temperature=0.0, openai_api_key=openai_api_key)
    chain = prompt | model | parser
    
    # 최대 재시도 횟수(n=3)만큼 평가 수행
    retry_count = 0
    while retry_count < max_retries:
        try:
            return chain.invoke({
                "criterion": simplified_criterion,
                "original_sql": original_sql,
                "evaluation_criterion_example1": evaluation_criterion_example1,
                "original_sql_example1": original_sql_example1,
                "corrected_sql_example1": corrected_sql_example1,
                "evaluation_criterion_example2": evaluation_criterion_example2,
                "original_sql_example2": original_sql_example2,
                "corrected_sql_example2": corrected_sql_example2
            }, config=config)
        except Exception as e:
            retry_count += 1
            print(f"⚠️ Evaluation error (retry {retry_count}): {e}")

    # 3번 모두 오류 발생 시, 기존 SQL 반환
    return {
        "simplified_criterion": simplified_criterion,
        "original_sql": original_sql,
        "corrected_sql": original_sql,
        "reason": f"Evaluation failed after {max_retries} attempts. Using original SQL.",
        "is_modified": "No"
    }

# 포함/제외 기준 각각에 대해 평가 수행
def evaluate_sql_queries(
    sql_generation_dict: Dict[str, List[Dict[str, str]]],
    config=None
) -> Dict[str, List[Dict[str, str]]]:
 
    result = {"inclusion_criteria": [], "exclusion_criteria": []}

    for section in ["inclusion_criteria", "exclusion_criteria"]:
        for item in sql_generation_dict.get(section, []):
            simplified_criterion = item.get("simplified_criterion", "")
            original_sql = item.get("sql_query", "")

            evaluated = evaluate_single_query(
                simplified_criterion=simplified_criterion,
                original_sql=original_sql,
                config=config
            )

            if "corrected_sql" not in evaluated:
                evaluated = {
                    "simplified_criterion": simplified_criterion,
                    "original_sql": original_sql,
                    "corrected_sql": original_sql,
                    "reason": "No result returned.",
                    "is_modified": "No"
                }

            result[section].append(evaluated)

    return result
