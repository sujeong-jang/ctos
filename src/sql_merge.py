def merge_sql_rowwise_clean(evaluation: dict) -> str:
    if not evaluation or not isinstance(evaluation, dict):
        return None

    # Prepare inclusion and exclusion queries
    inclusion_queries = [
        f"({item['corrected_sql'].strip().rstrip(';')})"
        for item in evaluation.get("inclusion_criteria", [])
        if item.get("corrected_sql")
    ]

    exclusion_queries = [
        f"({item['corrected_sql'].strip().rstrip(';')})"
        for item in evaluation.get("exclusion_criteria", [])
        if item.get("corrected_sql")
    ]

    if not inclusion_queries:
        return None  # At least one inclusion criterion is required

    inclusion_block = "\nINTERSECT\n".join(inclusion_queries)

    if exclusion_queries:
        exclusion_block = "\nUNION\n".join(exclusion_queries)
        final_sql = f"""
        SELECT person_id
        FROM (
            {inclusion_block}
        ) AS included
        WHERE person_id NOT IN (
            {exclusion_block}
        );
        """.strip()
    else:
        final_sql = f"{inclusion_block};"

    return final_sql
