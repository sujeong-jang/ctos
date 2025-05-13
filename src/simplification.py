from pydantic import BaseModel
from typing import List, Optional
from langchain.prompts import PromptTemplate
from langchain.chat_models import ChatOpenAI
from langchain_core.output_parsers import JsonOutputParser


def get_simplification_format_instruction():
    class Criterion(BaseModel):
        simplified_criterion: str

    class Criteria(BaseModel):
        inclusion_criteria: List[Criterion]
        exclusion_criteria: Optional[List[Criterion]] = None

    criterion_parser = JsonOutputParser(pydantic_object=Criteria)
    return criterion_parser, criterion_parser.get_format_instructions()


def criterion_simplification(criteria_text, config=None):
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

    model = ChatOpenAI(model_name="gpt-4", temperature=0.0)
    chain = prompt | model | criterion_parser
    return chain.invoke({"criterion": criteria_text}, config=config)
