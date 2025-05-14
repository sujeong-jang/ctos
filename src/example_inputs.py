# For information extraction
info_criteria_example1 = """
    {
        "criterion": "Healthy overweight (BMI >-95th) youth between 12 and 18 years of age.",
        "category": "Demographic Eligibility"
    }
"""
info_example1 = """
    {
        "Healthy overweight (BMI >-95th) youth between 12 and 18 years of age": [
            {
                "clinical_term": "BMI",
                "medical_terminology_system": "SNOMED",
                "code": "60621009",
                "value": "95th percentile",
                "attribute": "greater than",
                "temporal": "",
                "negation": "No",
                "domain": "Measurement"
            },
            {
                "clinical_term": "age",
                "medical_terminology_system": "",
                "code": "",
                "value": "12 and 18",
                "attribute": "between",
                "temporal": "",
                "negation": "No",
                "domain": "Demographic"
            }
        ]
    }
"""

info_criteria_example2 = """
    {
        "criterion": "Individuals with LDL cholesterol levels above 160 mg/dL and a diagnosis of hypertension within the past 6 months.",
        "category": "Health and Medical History"
    }
"""
info_example2 = """
    {
        "Individuals with LDL cholesterol levels above 160 mg/dL and a diagnosis of hypertension within the past 6 months.": [
            {
                "clinical_term": "LDL cholesterol",
                "medical_terminology_system": "LOINC",
                "code": "2089-1",
                "value": "160 mg/dL",
                "attribute": "greater than",
                "temporal": "",
                "negation": "No",
                "domain": "Measurement"
            },
            {
                "clinical_term": "hypertension",
                "medical_terminology_system": "SNOMED",
                "code": "38341003",
                "value": "",
                "attribute": "",
                "temporal": "within the past 6 months",
                "negation": "No",
                "domain": "Condition"
            }
        ]
    }
"""

# For SQL generation
sql_generation_criterion_example1 = """
    Receiving metformin therapy for at least 4 months, administered to maintain hemoglobin A1c (HbA1c) within the range of 6.0% to 7.0%
"""

data_fields_example1 = """
    [{
          "clinical_term": "metformin therapy",
          "medical_terminology_system": "RxNorm",
          "code": "860975",
          "value": "4 months",
          "attribute": "for at least",
          "temporal": "",
          "negation": "No",
          "domain": "Drug"
        },
        {
          "clinical_term": "hemoglobin A1c",
          "medical_terminology_system": "LOINC",
          "code": "4548-4",
          "value": "6.0% to 7.0%",
          "attribute": "range",
          "temporal": "",
          "negation": "No",
          "domain": "Measurement"
    }]
"""
generated_sql_example1 = """
    {
      "simplified_criterion": "Receiving metformin therapy for at least 4 months, administered to maintain hemoglobin A1c (HbA1c) within the range of 6.0% to 7.0%",
      "sql_query": "SELECT de.person_id FROM drug_exposure de JOIN measurement m ON de.person_id = m.person_id JOIN concept c1 ON de.drug_concept_id = c1.concept_id JOIN concept c2 ON m.measurement_concept_id = c2.concept_id WHERE c1.concept_code = '860975' AND c1.vocabulary_id = 'RxNorm' AND de.drug_exposure_start_date <= (CURRENT_DATE - INTERVAL '4 months') AND c2.concept_code = '4548-4' AND c2.vocabulary_id = 'LOINC' AND m.value_as_number BETWEEN 6.0 AND 7.0;"
    }
"""

sql_generation_criterion_example2 = """
    Children aged 3 to 12 years diagnosed with acute lymphoblastic leukemia (ALL), with alanine aminotransferase (ALT) less than 2 times the upper limit of normal.    
"""

data_fields_example2 = """
    [{
      "clinical_term": "acute lymphoblastic leukemia",
      "medical_terminology_system": "SNOMED CT",
      "code": "91857003",
      "value": "",
      "attribute": "",
      "temporal": "",
      "negation": "No",
      "domain": "Condition"
    },
    {
      "clinical_term": "age",
      "medical_terminology_system": "",
      "code": "",
      "value": "3 to 12",
      "attribute": "between",
      "temporal": "",
      "negation": "No",
      "domain": "Demographic"
    },
    {
      "clinical_term": "alanine aminotransferase",
      "medical_terminology_system": "LOINC",
      "code": "1742-6",
      "value": "2 x ULN",
      "attribute": "less than",
      "temporal": "",
      "negation": "No",
      "domain": "Measurement"
    }]
"""
generated_sql_example2 = """
    {
  "simplified_criterion": "Children aged 3 to 12 years diagnosed with acute lymphoblastic leukemia (ALL), with alanine aminotransferase (ALT) less than 2 times the upper limit of normal.",
  "sql_query": "SELECT p.person_id FROM person p JOIN condition_occurrence co ON p.person_id = co.person_id JOIN measurement m ON p.person_id = m.person_id JOIN concept c1 ON co.condition_concept_id = c1.concept_id JOIN concept c2 ON m.measurement_concept_id = c2.concept_id WHERE c1.concept_code = '91857003' AND c1.vocabulary_id = 'SNOMED' AND p.year_of_birth BETWEEN EXTRACT(YEAR FROM CURRENT_DATE) - 12 AND EXTRACT(YEAR FROM CURRENT_DATE) - 3 AND c2.concept_code = '1742-6' AND c2.vocabulary_id = 'LOINC' AND m.value_as_number < (2 * m.range_high);"
    }
"""

# For evaluation
evaluation_criterion_example1 = """
    Patients with INR between 2.0 and 3.0 within the last 3 months
"""
original_sql_example1 = """
    SELECT m.person_id
    FROM measurement m
    JOIN concept c ON m.measurement_concept_id = c.concept_id
    WHERE c.concept_code = '34714-6'
        AND m.value_as_number BETWEEN 2.0 AND 3.0;
"""
corrected_sql_example1 = """
    {
        "simplified_criterion": "Patients with INR between 2.0 and 3.0 within the last 3 months",
        "original_sql": \"""
          SELECT m.person_id
          FROM measurement m
          JOIN concept c ON m.measurement_concept_id = c.concept_id
          WHERE c.concept_code = '34714-6'
            AND m.value_as_number BETWEEN 2.0 AND 3.0;
          \""",
        "corrected_sql": \"""
          SELECT m.person_id
          FROM measurement m
          JOIN concept c ON m.measurement_concept_id = c.concept_id
          WHERE c.concept_code = '34714-6'
            AND c.vocabulary_id = 'LOINC'
            AND m.value_as_number BETWEEN 2.0 AND 3.0
            AND m.measurement_date >= CURRENT_DATE - INTERVAL '3 months';
          \""",
        "reason": "The original SQL did not filter by vocabulary_id and did not apply the 3-month temporal condition. The corrected query includes 'LOINC' vocabulary filtering and a date constraint using measurement_date.",
        "is_modified": "Yes"
    }
"""

evaluation_criterion_example2 = """
    Patients diagnosed with chronic kidney disease (CKD) within the past year and with an estimated glomerular filtration rate (eGFR) less than 60 mL/min/1.73m² in the last 90 days
"""
original_sql_example2 = """
    SELECT m.person_id
    FROM measurement m
    JOIN concept c ON m.measurement_concept_id = c.concept_id
    WHERE c.concept_code = '33914-3'
      AND m.value_as_number < 60;
"""
corrected_sql_example2 = """
    {
        "simplified_criterion": "Patients diagnosed with chronic kidney disease (CKD) within the past year and with an estimated glomerular filtration rate (eGFR) less than 60 mL/min/1.73m² in the last 90 days",
        "original_sql": \"""
          SELECT m.person_id
          FROM measurement m
          JOIN concept c ON m.measurement_concept_id = c.concept_id
          WHERE c.concept_code = '33914-3'
            AND m.value_as_number < 60;
        \""",
        "corrected_sql": \"""
          SELECT m.person_id
          FROM condition_occurrence co
          JOIN concept c1 ON co.condition_concept_id = c1.concept_id
          JOIN measurement m ON co.person_id = m.person_id
          JOIN concept c2 ON m.measurement_concept_id = c2.concept_id
          WHERE c1.concept_code = '431855005'
            AND c1.vocabulary_id = 'SNOMED'
            AND co.condition_start_date >= CURRENT_DATE - INTERVAL '1 year'
            AND c2.concept_code = '33914-3'
            AND c2.vocabulary_id = 'LOINC'
            AND m.value_as_number < 60
            AND m.measurement_date >= CURRENT_DATE - INTERVAL '90 days';
        \""",
        "reason": "The original SQL only filters by eGFR without including the CKD diagnosis or time conditions. The corrected SQL adds diagnosis filtering (SNOMED: 431855005 for CKD), a 1-year diagnosis window, vocabulary constraints, and a 90-day window for the eGFR measurement.",
        "is_modified": "Yes"
    }
"""
