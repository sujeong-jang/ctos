from pydantic import BaseModel
from langchain.prompts import PromptTemplate
from langchain.chat_models import ChatOpenAI
from langchain_core.output_parsers import JsonOutputParser

from src.example_inputs import sql_example_criterion, data_field_example, sql_example
import json


def get_sql_format_instruction():
    class Criterion(BaseModel):
        simplified_criterion: str
        sql_query: str

    parser = JsonOutputParser(pydantic_object=Criterion)
    return parser, parser.get_format_instructions()


def sql_query_generation(example_fields_json, example_sql_json, criterion_text, criterion_fields_json, config=None):
    parser, format_instruction = get_sql_format_instruction()

    prompt = PromptTemplate(
        template="""
        You are a medical data engineer responsible for writing precise SQL queries using the OMOP CDM PostgreSQL schema.

        {format_instructions}

        Example Criterion:
        {sql_example_criterion}

        Example Data Fields:
        {example_fields_json}

        Example SQL:
        {example_sql_json}

        Simplified Criterion:
        {criterion_text}

        Data Fields:
        {criterion_fields_json}
        """,
        input_variables=[
            "example_fields_json", "example_sql_json",
            "criterion_text", "criterion_fields_json", "sql_example_criterion"
        ],
        partial_variables={"format_instructions": format_instruction},
    )

    model = ChatOpenAI(model_name="gpt-4", temperature=0.0)
    chain = prompt | model | parser

    return chain.invoke({
        "example_fields_json": example_fields_json,
        "example_sql_json": example_sql_json,
        "criterion_text": criterion_text,
        "criterion_fields_json": criterion_fields_json,
        "sql_example_criterion": sql_example_criterion
    }, config=config)


def get_sql_json(criteria_dict, config=None):
    result = {"inclusion_criteria": [], "exclusion_criteria": []}

    for key in ["inclusion_criteria", "exclusion_criteria"]:
        for item in criteria_dict.get(key, []):
            criterion = list(item.keys())[0]
            fields = item[criterion]
            output = sql_query_generation(
                example_fields_json=data_field_example,
                example_sql_json=sql_example,
                criterion_text=criterion,
                criterion_fields_json=json.dumps(fields, indent=2),
                config=config
            )
            result[key].append(output)

    return result
