# classification.py
from typing import Dict, Any, List
from langchain.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
from langchain_core.output_parsers import JsonOutputParser
from pydantic import BaseModel

# GPT 출력 형식 정의
def get_classification_format_instruction():
    class Criterion(BaseModel):
        criterion: str
        category: str

    criterion_parser = JsonOutputParser(pydantic_object=Criterion)
    return criterion_parser, criterion_parser.get_format_instructions()


def criterion_classification(criterion, config=None):
    criterion_parser, format_instruction = get_classification_format_instruction()

    prompt = PromptTemplate(
        template="""
        Your task is to classify the given criterion into one of the following categories.

        Classification categories include:
        - Demographic Eligibility: Related to basic demographic characteristics like age, gender, race, and ethnicity.
        - Location and Accessibility: Focuses on geographic location and accessibility to study sites.
        - Consent and Comprehension: Ensures participants can give informed consent.
        - Study Commitment: Assesses participants' willingness and ability to comply with the study procedures.
        - Health and Medical History: Pertains to participants' past and present health conditions.
        - Behavioral and Lifestyle: Concerns participants' lifestyle choices and behaviors.
        - Treatment and Medication History: Involves history of treatments and medication use.
        - Disease or Condition Specific: Relates directly to the disease or condition being studied.
        - Participant Relationship: Includes criteria related to social and familial relationships.
        - Regulatory and Ethical: Ensures the study meets regulatory requirements and ethical standards.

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

def classify_criteria(segmentation_result: Dict[str, List[str]], config=None) -> Dict[str, List[Dict[str, str]]]:
    def classify_list(criteria_list: List[str]) -> List[Dict[str, str]]:
        return [criterion_classification(crit, config=config) for crit in criteria_list]

    return {
        "inclusion_criteria": classify_list(segmentation_result.get("inclusion_criteria", [])),
        "exclusion_criteria": classify_list(segmentation_result.get("exclusion_criteria", []))
    }