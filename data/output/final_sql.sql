SELECT DISTINCT person_id 
FROM 
(
    SELECT p.person_id 
    FROM person p 
    WHERE EXTRACT(YEAR FROM AGE(CURRENT_DATE, TO_DATE(CONCAT(p.year_of_birth, '-', p.month_of_birth, '-', p.day_of_birth), 'YYYY-MM-DD'))) BETWEEN 18 AND 65
    INTERSECT
    SELECT co.person_id 
    FROM condition_occurrence co 
    JOIN concept c ON co.condition_concept_id = c.concept_id 
    WHERE c.concept_code = '44054006' AND c.vocabulary_id = 'SNOMED' AND co.condition_start_date >= (CURRENT_DATE - INTERVAL '5 years')
) AS inclusion
WHERE person_id NOT IN 
(
    SELECT p.person_id 
    FROM person p 
    LEFT JOIN condition_occurrence co ON p.person_id = co.person_id 
    JOIN concept c ON co.condition_concept_id = c.concept_id 
    WHERE c.concept_code = '609563000' AND c.vocabulary_id = 'SNOMED'
);