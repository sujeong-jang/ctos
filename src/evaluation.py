from pydantic import BaseModel
from typing import Literal, Dict, Any
from langchain.prompts import PromptTemplate
from langchain.chat_models import ChatOpenAI
from langchain_core.output_parsers import JsonOutputParser

from src.example_inputs import criterion_example, original_sql_example, corrected_sql_example


def get_evaluation_format_instruction():
    """
    Returns the output parser and format instructions
    for SQL evaluation based on OMOP CDM best practices.
    """
    class Criterion(BaseModel):
        simplified_criterion: str
        original_sql: str
        corrected_sql: str
        reason: str
        is_modified: Literal["Yes", "No"]

    parser = JsonOutputParser(pydantic_object=Criterion)
    return parser, parser.get_format_instructions()


def evaluate_query(
    criterion: str,
    original_sql: str,
    config=None
) -> Dict[str, Any]:
    """
    Evaluates whether the SQL query correctly implements the simplified criterion.
    If not, returns a corrected version along with the reason.
    """
    parser, format_instruction = get_evaluation_format_instruction()

    prompt = PromptTemplate(
        template="""
        You are a clinical informatics and OMOP-CDM expert.
        Your task is to evaluate whether the SQL query correctly implements the given criterion.

        If the SQL is correct, return it unchanged and mark "is_modified": "No".
        If corrections are needed, return the corrected version, reason, and mark "is_modified": "Yes".

        {format_instructions}

        Criterion (example): {criterion_example}
        Original SQL (example): {original_sql_example}
        Corrected SQL (example): {corrected_sql_example}

        Criterion: {criterion}
        Original SQL: {original_sql}
        """,
        input_variables=[
            "criterion", "original_sql",
            "criterion_example", "original_sql_example", "corrected_sql_example"
        ],
        partial_variables={"format_instructions": format_instruction},
    )

    model = ChatOpenAI(model_name="gpt-4", temperature=0.0)
    chain = prompt | model | parser

    return chain.invoke({
        "criterion": criterion,
        "original_sql": original_sql,
        "criterion_example": criterion_example,
        "original_sql_example": original_sql_example,
        "corrected_sql_example": corrected_sql_example
    }, config=config)


def get_corrected_sql_json(sql_generation_dict: Dict[str, Any], config=None, max_retries: int = 3) -> Dict[str, Any]:
    """
    Evaluates and corrects all SQL queries from a row's sql_generation output.
    Automatically retries up to max_retries times.
    Falls back to original SQL if all retries fail.
    """
    result = {"inclusion_criteria": [], "exclusion_criteria": []}

    for section in ["inclusion_criteria", "exclusion_criteria"]:
        for item in sql_generation_dict.get(section, []):
            crit = item.get("simplified_criterion", "")
            sql = item.get("sql_query", "")

            success = False
            retry_count = 0

            while retry_count < max_retries and not success:
                try:
                    correction = evaluate_query(
                        criterion=crit,
                        original_sql=sql,
                        config=config
                    )
                    success = True
                except Exception as e:
                    retry_count += 1
                    print(f"⚠️ Evaluation error (retry {retry_count}): {e}")
                    if retry_count == max_retries:
                        correction = {
                            "corrected_sql": sql,
                            "reason": f"Evaluation failed after {max_retries} attempts. Using original SQL.",
                            "is_modified": "No"
                        }

            result[section].append({
                "simplified_criterion": crit,
                "original_sql": sql,
                "corrected_sql": correction.get("corrected_sql", sql),
                "reason": correction.get("reason", "No reason provided."),
                "is_modified": correction.get("is_modified", "No")
            })

    return result

