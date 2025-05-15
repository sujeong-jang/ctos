#info_extraction_concept_mapping.py
from pydantic import BaseModel
from typing import List, Dict, Any
from langchain.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
from langchain_core.output_parsers import JsonOutputParser
from src.example_inputs import info_criteria_example1, info_example1, info_criteria_example2, info_example2
import json


def get_info_format_instruction():
    class Criterion(BaseModel):
        clinical_term: str
        medical_terminology_system: str
        code: str
        value: str
        attribute: str
        temporal: str
        negation: str
        domain: str

    parser = JsonOutputParser(pydantic_object=Criterion)
    return parser, parser.get_format_instructions()


def extract_single_medical_info(criterion: str, config=None) -> Dict[str, Any]:
    parser, format_instruction = get_info_format_instruction()

    prompt = PromptTemplate(
        template="""
        ## Task:
        - Extract and structure clinical terms from simplified clinical trial eligibility criteria for SQL query generation.
        - Each criterion description can include multiple clinical terms.
        - The processing pipeline must follow these steps:
            1. Extract clinical terms from the criteria.
            2. For each clinical term, identify the associated value, attribute (e.g., comparison operators), temporal information, and negation, if present.
            3. Map each clinical term to a standardized concept by referencing the OHDSI Athena database (https://athena.ohdsi.org/search-terms/start) to obtain the appropriate medical terminology system, code, and domain.
        - If a clinical term appears in both abbreviation and full name form, retain only the full name.
        - If a clinical term is provided only as an abbreviation, expand it to its full name prior to processing.
        - Your output must follow the definitions in ##Term Definitions and the rules in ##Domain Classification Rules.

        ## Term Definitions:
        - clinical_term: The medical concept or condition mentioned in the criteria (e.g., "diabetes mellitus").
        - value: A numeric or categorical value associated with the clinical term.
        - attribute: A comparison operator that qualifies the value (e.g., "greater than").
        - temporal: A time-related condition (e.g., "within the past 6 months").
        - negation: Indicates whether the clinical concept is explicitly excluded.
        - medical_terminology_system: The standardized terminology used to map the clinical term (e.g., SNOMED CT, LOINC).
        - code: The standardized concept code for the term.
        - domain: The OMOP CDM domain to which the term belongs (e.g., Condition, Measurement, Drug).

        ## Domain Classification Rules:
        - Use "Condition" for diseases or diagnoses.
        - Use "Measurement" for quantifiable observations. (e.g., “blood pressure > 140 mmHg”)
        - Use "Observation" for subjective symptoms. (e.g., “complains of fatigue”)
        - Use other OMOP domains (Drug, Procedure, etc.) as appropriate.
        - When in doubt, prefer "Measurement" if numeric thresholds or units are present.

        {format_instructions}

        Simplified criterion (example1):  
        {info_criteria_example1}  
        Information extraction (example1):  
        {info_example1}

        Simplified criterion (example2):  
        {info_criteria_example2}  
        Information extraction (example2):  
        {info_example2}

        Simplified criterion:  
        {criterion}

        """,
        input_variables=["info_criteria_example1", "info_example1", "info_criteria_example2", "info_example2", "criterion"],
        partial_variables={"format_instructions": format_instruction},
    )

    openai_api_key = (config or {}).get("openai_api_key")
    if not openai_api_key:
        raise ValueError("OPENAI_API_KEY not found in config or environment.")

    model = ChatOpenAI(model_name="gpt-4", temperature=0.0, openai_api_key=openai_api_key)
    chain = prompt | model | parser

    return chain.invoke(
        {
            "info_criteria_example1": json.dumps(info_criteria_example1, indent=2),
            "info_example1": json.dumps(info_example1, indent=2),
            "info_criteria_example2": json.dumps(info_criteria_example2, indent=2),
            "info_example2": json.dumps(info_example2, indent=2),
            "criterion": criterion,
        },
        config=config,
    )


def extract_information(
    criteria_dict: Dict[str, List[Dict[str, str]]],
    config=None
) -> Dict[str, List[Dict[str, Any]]]:
    result = {"inclusion_criteria": [], "exclusion_criteria": []}

    for key in ["inclusion_criteria", "exclusion_criteria"]:
        for item in criteria_dict.get(key, []):
            # Compatible with both {"criterion": "..."} and {"simplified_criterion": "..."}
            criterion_text = item.get("criterion") or item.get("simplified_criterion")
            if criterion_text:
                extracted_info = extract_single_medical_info(criterion_text, config=config)
                result[key].append({criterion_text: extracted_info})

    return result
