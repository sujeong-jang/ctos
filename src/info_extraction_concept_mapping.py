from pydantic import BaseModel
from typing import List
from langchain.prompts import PromptTemplate
from langchain.chat_models import ChatOpenAI
from langchain_core.output_parsers import JsonOutputParser
from src.example_inputs import criteria_example, info_example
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


def medical_info_extraction(criteria_example, info_example, criteria_json, config=None):
    parser, format_instruction = get_info_format_instruction()

    prompt = PromptTemplate(
        template="""
        Extract structured information from clinical criterion and map to OMOP CDM concepts.

        {format_instructions}

        Example criteria:
        {criteria_example}

        Example extraction:
        {info_example}

        Criterion:
        {criteria_json}
        """,
        input_variables=["criteria_example", "info_example", "criteria_json"],
        partial_variables={"format_instructions": format_instruction},
    )

    model = ChatOpenAI(model_name="gpt-4", temperature=0.0)
    chain = prompt | model | parser

    return chain.invoke(
        {
            "criteria_example": json.dumps(criteria_example, indent=2),
            "info_example": json.dumps(info_example, indent=2),
            "criteria_json": criteria_json,
        },
        config=config,
    )


def get_information_json(criteria_dict, config=None):
    result = {"inclusion_criteria": [], "exclusion_criteria": []}

    for key in ["inclusion_criteria", "exclusion_criteria"]:
        for item in criteria_dict.get(key, []):
            crit = item.get("criterion")
            if crit:
                extracted = medical_info_extraction(
                    criteria_example, info_example, crit, config=config
                )
                result[key].append({crit: extracted})
    return result
