# merge.py
from langchain.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
from langchain_core.output_parsers import StrOutputParser


def merge_sql_with_gpt(evaluated_sqls: dict, config=None) -> str:
    """
    Use GPT to merge evaluated SQL queries (with their corresponding criteria) into a final SQL.
    """
    inclusion_items = evaluated_sqls.get("inclusion_criteria", [])
    exclusion_items = evaluated_sqls.get("exclusion_criteria", [])

    def format_items(items):
        return "\n\n".join([
            f"- Criterion: {item.get('simplified_criterion', 'N/A')}\n  SQL:\n{item.get('corrected_sql', '').strip()}"
            for item in items if item.get("corrected_sql")
        ])

    inclusion_block = format_items(inclusion_items)
    exclusion_block = format_items(exclusion_items) if exclusion_items else "None"

    if not inclusion_block.strip():
        raise ValueError("No valid inclusion SQLs to merge.")

    prompt = PromptTemplate(
        template="""
            You are a clinical informatics expert specializing in OMOP-CDM-based patient cohort selection using SQL.

            ## Task
            Generate a single, correct, and optimized SQL query that implements all of the inclusion and exclusion criteria provided below. Each criterion is paired with its SQL implementation.

            ## Instructions
            - Use `INTERSECT` to combine inclusion criteria (AND logic).
            - Use `NOT IN`, `NOT EXISTS`, or `EXCEPT` to apply exclusion logic (patients who meet exclusion criteria must be removed).
            - Always use `SELECT DISTINCT person_id` as the final output.
            - Maintain valid SQL syntax across OMOP-CDM tables (e.g., `condition_occurrence`, `person`, `concept`).
            - Avoid using `NOT (...)` inside a subquery that is itself wrapped with `NOT IN` — this causes logic inversion and incorrect exclusions.
            - If an exclusion query uses `NOT (...)`, assume it is logically inverted and rewrite it as a direct positive condition. Then use `NOT IN (...)` on that positive query.
            - If a SQL query appears logically flawed or improperly negated, correct it before merging.
            - Add a semicolon at the end of the final query.
            - Ensure that exclusion logic works by first selecting the patients who meet the exclusion condition (e.g., a diagnosis), then excluding them. Do not try to "negate the negation".

            ## Inclusion Criteria and SQL:
            {inclusion_block}

            ## Exclusion Criteria and SQL:
            {exclusion_block}

            Return only the final SQL query.
            ## Final merged SQL:
        """,
        input_variables=["inclusion_block", "exclusion_block"]
    )

    openai_api_key = (config or {}).get("openai_api_key")
    if not openai_api_key:
        raise ValueError("OPENAI_API_KEY not found in config.")

    model = ChatOpenAI(model_name="gpt-4", temperature=0.0, openai_api_key=openai_api_key)
    chain = prompt | model | StrOutputParser()

    final_sql = chain.invoke({
        "inclusion_block": inclusion_block,
        "exclusion_block": exclusion_block
    }, config=config)

    return final_sql.strip()
