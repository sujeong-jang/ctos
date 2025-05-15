#filtering.py
import json

def remove_criteria(criteria_text, categories_to_remove):
    """
    Remove criteria entries whose category is in the categories_to_remove list.

    Args:
        criteria_text (str or dict): JSON string or dictionary of classified criteria.
        categories_to_remove (list): List of category names to filter out.

    Returns:
        dict: Filtered criteria with only the desired categories.
    """
    if isinstance(criteria_text, str):
        criteria_json = json.loads(criteria_text)
    else:
        criteria_json = criteria_text

    filtered_data = {"inclusion_criteria": [], "exclusion_criteria": []}

    for inclusion in criteria_json.get("inclusion_criteria", []):
        if inclusion["category"] not in categories_to_remove:
            filtered_data["inclusion_criteria"].append(inclusion)

    for exclusion in criteria_json.get("exclusion_criteria", []):
        if exclusion["category"] not in categories_to_remove:
            filtered_data["exclusion_criteria"].append(exclusion)

    return filtered_data
