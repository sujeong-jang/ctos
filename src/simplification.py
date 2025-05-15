# simplification.py
from pydantic import BaseModel
from typing import List, Optional, Dict
from langchain.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
from langchain_core.output_parsers import JsonOutputParser

# GPT 출력 형식 정의
def get_simplification_format_instruction():
    class Criterion(BaseModel):
        simplified_criterion: str

    criterion_parser = JsonOutputParser(pydantic_object=Criterion)
    return criterion_parser, criterion_parser.get_format_instructions()

# eligibility criterion 문장 단순화 수행
def simplify_single_criterion(criterion: str, config=None) -> Dict[str, str]:
    criterion_parser, format_instruction = get_simplification_format_instruction()

    prompt = PromptTemplate(
        template="""
        ##Task
        - Remove unnecessary or irrelevant text before converting eligibility criteria into SQL queries based on the OMOP CDM.
        - Simplify the given criterion based on the following ##Sentence-level Rules and ##Phrase-level Rules.

        ##Sentence-level Rules
        - Information related to research activity authorization should be omitted.
        - Criteria requiring patient interview or investigator judgment should be omitted.
        - Criteria related to informed consent or willingness to comply with the study protocol should be omitted.

        ## Phrase-level
        - Phrases related to demographics (e.g., age and gender) and pregnancy status should always be retained.
        - Phrases referring to imaging procedures for ruling out conditions should be omitted unless they include clinical findings.
        - Phrases containing broad or vague clinical concepts should be omitted, while specific and clearly defined examples should be retained.
        - Phrases combining general disease conditions with specific measurements should be simplified by retaining only the measurements.
        - Phrases referring to measurements without explicit or implicit value thresholds should be omitted.

        {format_instructions}

        Criterion: {criterion}
        Output:
        """,
        input_variables=["criterion"],
        partial_variables={"format_instructions": format_instruction},
    )

    openai_api_key = (config or {}).get("openai_api_key")
    if not openai_api_key:
        raise ValueError("OPENAI_API_KEY not found in config or environment.")

    model = ChatOpenAI(model_name="gpt-4", temperature=0.0, openai_api_key=openai_api_key)
    chain = prompt | model | criterion_parser
    return chain.invoke({"criterion": criterion}, config=config)


def simplify_criteria(
    segmentation_result: Dict[str, List[str]],
    config=None
) -> Dict[str, List[Dict[str, str]]]:
    def simplify_list(criteria_list: List[str]) -> List[Dict[str, str]]:
        return [simplify_single_criterion(crit, config=config) for crit in criteria_list]

    return {
        "inclusion_criteria": simplify_list(segmentation_result.get("inclusion_criteria", [])),
        "exclusion_criteria": simplify_list(segmentation_result.get("exclusion_criteria", []))
    }
