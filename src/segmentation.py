# segmentation.py
from pydantic import BaseModel
from typing import List, Optional
from langchain.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
from langchain_core.output_parsers import JsonOutputParser


# Eligibility criteria를 파싱하기 위한 출력 형식과 파서 생성
def get_segmentation_format_instruction():
    class Criteria(BaseModel):
        inclusion_criteria: List[str]
        exclusion_criteria: Optional[List[str]] = None

    criterion_parser = JsonOutputParser(pydantic_object=Criteria)
    criterion_format_instruction = criterion_parser.get_format_instructions()
    return criterion_parser, criterion_format_instruction

# 입력된 eligibility criteria 텍스트를 분리 및 구조화
def criteria_segmentation(criteria_text, config=None):
    criterion_parser, format_instruction = get_segmentation_format_instruction()

    prompt = PromptTemplate(
        template="""
        Your task is to segment the eligibility criteria text into individual criteria.

        Follow these rules for segmentation:
        - Group logically connected items ('or', 'and', etc.)
        - Include sub-criteria or examples in the same criterion.

        {format_instructions}

        Eligibility criteria text: {criteria_text}
        """,
        input_variables=["criteria_text"],
        partial_variables={"format_instructions": format_instruction},
    )
    
    # OpenAI API 키 설정
    openai_api_key = (config or {}).get("openai_api_key")
    if not openai_api_key:
        raise ValueError("OPENAI_API_KEY not found in config or environment.")

    model = ChatOpenAI(model_name="gpt-4", temperature=0.0, openai_api_key=openai_api_key)
    chain = prompt | model | criterion_parser
    return chain.invoke({"criteria_text": criteria_text}, config=config)
