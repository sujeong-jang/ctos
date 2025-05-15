#sql_generation.py
from pydantic import BaseModel
from typing import Dict, List, Any
from langchain.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
from langchain_core.output_parsers import JsonOutputParser
from src.example_inputs import (
    sql_generation_criterion_example1,
    data_fields_example1,
    generated_sql_example1,
    sql_generation_criterion_example2,
    data_fields_example2,
    generated_sql_example2
)
import json


def get_sql_format_instruction():
    class Criterion(BaseModel):
        simplified_criterion: str
        sql_query: str

    parser = JsonOutputParser(pydantic_object=Criterion)
    return parser, parser.get_format_instructions()


def generate_sql_for_criterion(
    simplified_criterion: str,
    criterion_fields: Dict[str, Any],
    config=None
) -> Dict[str, str]:
    parser, format_instruction = get_sql_format_instruction()

    prompt = PromptTemplate(
        template="""
        You are a medical data engineer responsible for writing precise SQL queries using the OMOP CDM PostgreSQL schema.

        ## Task:
        - Use the provided simplified criterion and extracted data fields to write a PostgreSQL SQL query.
        - **Always use concept_code** by joining with the `concept` table. Do **not** use concept_id directly.
        - Choose the appropriate OMOP table (e.g., condition_occurrence, observation, drug_exposure) based on the clinical term and context.
        - Apply filters such as "between", "greater than", "within X months", or negations accordingly.
        - Return only ‘person_id’ in the final SELECT clause.

        ## Note:
        - Each data field contains: `clinical_term`, `value`, `attribute`, `temporal`, `negation`, and `standard_code` (list of tuples: `(vocabulary, code)`).
        - You may use JOINs on the `concept` table using concept_code (e.g., `JOIN concept c ON t.concept_id = c.concept_id AND c.concept_code = 'XYZ'`).

        ##Schema
        - person(person_id, gender_concept_id, year_of_birth, month_of_birth, day_of_birth, race_concept_id, ethnicity_concept_id)
        - condition_occurrence(condition_concept_id, condition_start_date, condition_end_date, condition_type_concept_id)
        - observation(observation_id, person_id, observation_concept_id, observation_date, value_as_number, value_as_string)
        -procedure_occurrence(procedure_occurrence_id, person_id, procedure_concept_id, procedure_date)
        - drug_exposure(drug_exposure_id, person_id, drug_concept_id, drug_exposure_start_date, drug_exposure_end_date, quantity, days_supply, route_concept_id, dose_unit_concept_ id)
        - device_exposure(device_exposure_id, person_id, device_exposure_start_date, device_exposure_end_date, device_type_concept_id, quantity, device_source_ concept_id)
        - concept(concept_id, concept_code, concept_name, domain_id, vocabulary_id, concept_class_id, standard_concept)

        {format_instructions}
        Output JSON only.

        Simplified criterion(example1):
        {sql_generation_criterion_example1}
        Data fields(example1):
        {data_fields_example1}
        SQL query:(example1)
        {generated_sql_example1}

        Simplified criterion(example2):
        {sql_generation_criterion_example2}
        Data fields(example2):
        {data_fields_example2}
        SQL query:(example2)
        {generated_sql_example2}

        Simplified criterion:
        {criterion}
        Data fields:
        {data_fields}
        SQL query:

        """,
        input_variables=[
            "sql_generation_criterion_example1", "data_fields_example1", "generated_sql_example1",
            "sql_generation_criterion_example2", "data_fields_example2", "generated_sql_example2",
            "criterion", "data_fields"
        ],
        partial_variables={"format_instructions": format_instruction},
    )

    openai_api_key = (config or {}).get("openai_api_key")
    if not openai_api_key:
        raise ValueError("OPENAI_API_KEY not found in config or environment.")

    model = ChatOpenAI(model_name="gpt-4", temperature=0.0, openai_api_key=openai_api_key)
    chain = prompt | model | parser

    return chain.invoke({
        "sql_generation_criterion_example1": sql_generation_criterion_example1,
        "data_fields_example1": data_fields_example1,
        "generated_sql_example1": generated_sql_example1,
        "sql_generation_criterion_example2": sql_generation_criterion_example2,
        "data_fields_example2": data_fields_example2,
        "generated_sql_example2": generated_sql_example2,
        "criterion": simplified_criterion,
        "data_fields": criterion_fields
    }, config=config)


def generate_sql_queries(
    info_dict: Dict[str, List[Dict[str, Dict[str, Any]]]],
    config=None
) -> Dict[str, List[Dict[str, str]]]:

    result = {"inclusion_criteria": [], "exclusion_criteria": []}

    for key in ["inclusion_criteria", "exclusion_criteria"]:
        for item in info_dict.get(key, []):
            criterion_text = list(item.keys())[0]
            criterion_fields = item[criterion_text]
            sql_result = generate_sql_for_criterion(
                simplified_criterion=criterion_text,
                criterion_fields=criterion_fields,
                config=config
            )
            result[key].append(sql_result)

    return result
