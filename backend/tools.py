from typing import Dict, Any, Optional, List, Tuple
from .database import MEDICATIONS, USERS
from thefuzz import process

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def fuzzy_match_suggestions(
    search_term: str, 
    candidates: List[str], 
    threshold: int = 60, 
    limit: int = 3
) -> Dict[str, Any]:
    """
    Performs fuzzy matching on a search term against a list of candidates.
    
    Args:
        search_term: The term to search for
        candidates: List of strings to match against
        threshold: Minimum score to consider a match (0-100)
        limit: Maximum number of matches to return
    
    Returns:
        Dict with status and suggestions:
        - If matches found: {"found": True, "matches": [...], "best_match": str, "best_score": int}
        - If no matches: {"found": False, "matches": [], "best_match": None, "best_score": 0}
    """
    if not candidates:
        return {
            "found": False,
            "matches": [],
            "best_match": None,
            "best_score": 0
        }
    
    matches = process.extract(search_term, candidates, limit=limit)
    print(f"DEBUG: Matches: {matches}")
    
    if not matches or matches[0][1] < threshold:
        return {
            "found": False,
            "matches": [],
            "best_match": None,
            "best_score": matches[0][1] if matches else 0
        }
    
    # Filter matches by threshold
    filtered_matches = [(name, score) for name, score in matches if score >= threshold]
    
    return {
        "found": True,
        "matches": filtered_matches,
        "best_match": filtered_matches[0][0],
        "best_score": filtered_matches[0][1]
    }

# ============================================================================
# TOOL FUNCTIONS
# ============================================================================

def search_inventory(name: str):
    print(f"--- TOOL: search_inventory START for '{name}' ---")
    
    # 1. Try exact match
    med = next((m for m in MEDICATIONS if m["name"].lower() == name.lower()), None)
    if med is not None:
        print(f"DEBUG: Exact match found: {med['name']}")
        return {"status": "found", "name": med["name"], "stock": med["stock"]}
    
    print(f"DEBUG: No exact match found for '{name}'. Starting fuzzy search...")
    
    # 2. Fuzzy Match using helper function
    INVENTORY = [item['name'] for item in MEDICATIONS]
    fuzzy_result = fuzzy_match_suggestions(name, INVENTORY, threshold=60, limit=3)
    
    print(f"DEBUG: Fuzzy result: {fuzzy_result}")
    
    if fuzzy_result["found"]:
        print(f"DEBUG: Best fuzzy match: '{fuzzy_result['best_match']}' with score {fuzzy_result['best_score']}")
        return {
            "status": "ambiguous", 
            "message": f"Product '{name}' not found. Did you mean '{fuzzy_result['best_match']}'?",
            "candidates": [match[0] for match in fuzzy_result["matches"]]
        }
    
    print(f"DEBUG: No suitable fuzzy matches found (threshold 60).")
    return {"status": "not_found", "message": f"No products found similar to '{name}'."}

def search_inventory_by_active_ingredient(active_ingredient: str) -> Dict[str, Any]:
    print(f"--- TOOL: search_inventory_by_active_ingredient for '{active_ingredient}' ---")
    """Gets a list of medications containing the active ingredient."""
    
    # Search for exact matches
    medications = [
        m["name"] for m in MEDICATIONS 
        if active_ingredient.lower() in [ai.lower() for ai in m["active_ingredients"]]
    ]
    
    if medications:
        print(f"DEBUG: Found {len(medications)} medications with '{active_ingredient}'")
        return {
            "status": "success",
            "medications": medications,
            "count": len(medications)
        }
    
    # Fallback: Fuzzy matching on all active ingredients
    print(f"DEBUG: No exact matches. Trying fuzzy search...")
    all_ingredients = []
    for m in MEDICATIONS:
        all_ingredients.extend(m["active_ingredients"])
    
    # Remove duplicates while preserving order
    all_ingredients = list(dict.fromkeys(all_ingredients))
    
    fuzzy_result = fuzzy_match_suggestions(active_ingredient, all_ingredients, threshold=70, limit=3)
    
    if fuzzy_result["found"]:
        return {
            "status": "suggestion",
            "medications": [],
            "suggestion": fuzzy_result["best_match"],
            "alternatives": [match[0] for match in fuzzy_result["matches"]],
            "message": f"No medications found with '{active_ingredient}'. Did you mean '{fuzzy_result['best_match']}'?"
        }
    
    print(f"DEBUG: No suitable matches found.")
    return {
        "status": "not_found",
        "medications": [],
        "message": f"No medications found containing '{active_ingredient}'."
    }

def get_all_prescriptions(user_id: str) -> Dict[str, Any]:
    print(f"--- TOOL: get_all_prescriptions for '{user_id}' ---")
    """Gets all prescriptions for a user."""
    user = next((u for u in USERS if u["id"].upper() == user_id.upper()), None)
    if not user:
        return {
            "status": "error",
            "error": f"User with ID '{user_id}' not found."
        }
    return {
        "status": "success",
        "user_id": user["id"],
        "user_name": user["name"],
        "prescriptions": user["prescriptions"],
        "count": len(user["prescriptions"])
    }

def get_medication_info(name: str) -> Dict[str, Any]:
    print(f"--- TOOL: get_medication_info for '{name}' ---")
    """Provides factual information about a medication, including ingredients, dosage, and usage."""
    
    # Try exact match
    med = next((m for m in MEDICATIONS if m["name"].lower() == name.lower()), None)
    if med:
        print(f"DEBUG: Found info for '{med['name']}'")
        return {
            "status": "success",
            "name": med["name"],
            "active_ingredients": med["active_ingredients"],
            "dosage": med["dosage"],
            "usage": med["usage"],
            "requires_prescription": med["requires_prescription"],
            "drug_interactions": med["drug_interactions"]
        }
    
    # Fallback: Fuzzy matching
    print(f"DEBUG: Medication '{name}' not found. Trying fuzzy search...")
    INVENTORY = [item['name'] for item in MEDICATIONS]
    fuzzy_result = fuzzy_match_suggestions(name, INVENTORY, threshold=70, limit=3)
    
    if fuzzy_result["found"]:
        return {
            "status": "suggestion",
            "error": f"Medication '{name}' not found.",
            "suggestion": fuzzy_result["best_match"],
            "alternatives": [match[0] for match in fuzzy_result["matches"]],
            "message": f"Did you mean '{fuzzy_result['best_match']}'?"
        }
    
    print(f"DEBUG: No suitable matches found.")
    return {
        "status": "not_found",
        "error": f"Medication '{name}' not found."
    }

def check_inventory(name: str) -> Dict[str, Any]:
    print(f"Checking inventory for {name}")
    """Checks if a medication is in stock."""
    med = next((m for m in MEDICATIONS if m["name"].lower() == name.lower()), None)
    if not med:
        return {
            "status": "error",
            "error": f"Medication '{name}' not found."
        }
    return {
        "status": "success",
        "name": med["name"],
        "in_stock": med["stock"] > 0,
        "quantity": med["stock"]
    }

def verify_prescription(user_id: str, medication_name: str) -> Dict[str, Any]:
    print(f"Verifying prescription for {medication_name} by {user_id}")
    """Verifies if a specific user has a valid prescription for a medication."""

    user = next((u for u in USERS if u["id"].upper() == user_id.upper()), None)
    if not user:
        return {
            "status": "error",
            "error": f"User with ID '{user_id}' not found."
        }
    
    has_prescription = medication_name.lower() in [p.lower() for p in user["prescriptions"]]
    return {
        "status": "success",
        "user_id": user["id"],
        "user_name": user["name"],
        "medication": medication_name,
        "has_prescription": has_prescription
    }

def get_medication_prescription_status(medication_name: str) -> Dict[str, Any]:
    print(f"Checking if prescription is required for {medication_name}")
    """Checks if a prescription is required for a medication."""
    med = next((m for m in MEDICATIONS if m["name"].lower() == medication_name.lower()), None)
    if not med:
        return {
            "status": "error",
            "error": f"Medication '{medication_name}' not found."
        }
    return {
        "status": "success",
        "medication": medication_name,
        "requires_prescription": med["requires_prescription"]
    }

def check_purchase_eligibility(medication_name: str, user_id: str = None) -> Dict[str, Any]:
    print(f"Checking eligibility for {medication_name} (User ID: {user_id})")
    
    # 1. Find medication
    med = next((m for m in MEDICATIONS if m["name"].lower() == medication_name.lower()), None)
    
    if not med:
        return {
            "status": "error",
            "error": f"Medication '{medication_name}' not found."
        }

    # 2. If it's OTC, approve immediately
    if not med["requires_prescription"]:
        return {
            "status": "approved",
            "reason": "Over-the-counter",
            "requires_prescription": False,
            "message": f"{medication_name} is available over-the-counter. You can purchase it immediately."
        }

    # 3. If prescription required but no user_id provided
    if not user_id:
        return {
            "status": "missing_info",
            "missing_field": "user_id",
            "requires_prescription": True,
            "message": f"{medication_name} requires a prescription. Please ask the user for their User ID to verify."
        }

    # 4. Verify user and prescription
    user = next((u for u in USERS if u["id"].upper() == user_id.upper()), None)
    if not user:
        return {
            "status": "error",
            "error": f"User ID '{user_id}' not found."
        }

    has_prescription = medication_name.lower() in [p.lower() for p in user["prescriptions"]]
    
    if has_prescription:
        return {
            "status": "approved",
            "reason": "Valid Prescription Found",
            "requires_prescription": True,
            "user_id": user["id"],
            "user_name": user["name"],
            "message": f"User {user['name']} has a valid prescription for {medication_name}."
        }
    else:
        return {
            "status": "denied",
            "reason": "No Prescription",
            "requires_prescription": True,
            "user_id": user["id"],
            "user_name": user["name"],
            "message": f"User {user['name']} does not have a valid prescription for {medication_name}."
        }

def check_drug_interactions(medication_name: str) -> Dict[str, Any]:
    print(f"Checking drug interactions for {medication_name}")
    """Checks if a medication has any drug interactions."""
    
    # Try exact match
    med = next((m for m in MEDICATIONS if m["name"].lower() == medication_name.lower()), None)
    if med:
        print(f"DEBUG: Found drug interactions for '{medication_name}': {med['drug_interactions']}")
        return {
            "status": "success",
            "medication": medication_name,
            "drug_interactions": med["drug_interactions"],
            "has_interactions": len(med["drug_interactions"]) > 0
        }
    
    # Fallback: Fuzzy matching
    print(f"DEBUG: Medication '{medication_name}' not found. Trying fuzzy search...")
    INVENTORY = [item['name'] for item in MEDICATIONS]
    fuzzy_result = fuzzy_match_suggestions(medication_name, INVENTORY, threshold=70, limit=3)
    
    if fuzzy_result["found"]:
        return {
            "status": "suggestion",
            "error": f"Medication '{medication_name}' not found.",
            "suggestion": fuzzy_result["best_match"],
            "alternatives": [match[0] for match in fuzzy_result["matches"]],
            "message": f"Did you mean '{fuzzy_result['best_match']}'?"
        }
    
    print(f"DEBUG: No suitable matches found.")
    return {
        "status": "not_found",
        "error": f"Medication '{medication_name}' not found."
    }

def list_medications() -> Dict[str, Any]:
    print("Listing all medications")
    """Lists all available medications in the database."""
    medications = [m["name"] for m in MEDICATIONS]
    return {
        "status": "success",
        "medications": medications,
        "count": len(medications)
    }

# Tool definitions for OpenAI
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_medication_info",
            "description": "Get factual information about a medication (ingredients, dosage, usage).",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string", 
                        "description": "The official English generic name of the medication. If the user provides a name in another language or a local brand name, you must translate or map it to the English generic name before calling this function."
                    }
                },
                "required": ["name"]
            }
        }
    },
    # {
    #     "type": "function",
    #     "function": {
    #         "name": "check_inventory",
    #         "description": "Check if a medication is available in stock.",
    #         "parameters": {
    #             "type": "object",
    #             "properties": {
    #                 "name": {"type": "string", "description": "The name of the medication."}
    #             },
    #             "required": ["name"]
    #         }
    #     }
    # },
    {
        "type": "function",
        "function": {
            "name": "search_inventory",
            "description": "Primary tool to check if a medication is available in our pharmacy. Use this for ANY question like 'do you have...', 'is X in stock?', 'יש לכם אדוויל?'. If the user provides a brand name (like Advil) or Hebrew name, translate it to the phonetically closest English name before calling this.",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string", 
                        "description": "The search term. The inventory database is strictly English-only. If the user input is in any other language (or script), you MUST translate or phonetically transliterate it into the English alphabet before calling this function. Never send non-English characters. if the user entered a typo in the name keep it as is."
                    }
                },
                "required": ["name"]
            }
        }
    },
        {
        "type": "function",
        "function": {
            "name": "search_inventory_by_active_ingredient",
            "description": "Secondary tool to check if a medication is available in our pharmacy. Use this to get a list of medications containing the active ingredient.",
            "parameters": {
                "type": "object",
                "properties": {
                    "active_ingredient": {
                        "type": "string", 
                        "description": "The single active ingredient to search for (e.g., 'Acetaminophen')."
                    }
                },
                "required": ["active_ingredient"]
            }
        }
    },

    {
        "type": "function",
        "function": {
            "name": "get_all_prescriptions",
            "description": "Get all prescriptions for a user.",
            "parameters": {
                "type": "object",
                "properties": {
                    "user_id": {"type": "string", "description": "The unique ID of the user (e.g., U1)."},
                },
                "required": ["user_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "verify_prescription",
            "description": "Verify if a user has a prescription for a specific medication.",
            "parameters": {
                "type": "object",
                "properties": {
                    "user_id": {"type": "string", "description": "The unique ID of the user (e.g., U1)."},
                    "medication_name": {"type": "string", "description": "The name of the medication."}
                },
                "required": ["user_id", "medication_name"]
            }
        }
    },
        {
        "type": "function",
        "function": {
            "name": "get_medication_prescription_status",
            "description": "Get the prescription status for a specific medication.",
            "parameters": {
                "type": "object",
                "properties": {
                    "medication_name": {"type": "string", "description": "The name of the medication."}
                },
                "required": ["medication_name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "check_drug_interactions",
            "description": "Checks if a medication has any drug interactions.",
            "parameters": {
                "type": "object",
                "properties": {
                    "medication_name": {"type": "string", "description": "The name of the medication."}
                },
                "required": ["medication_name"]
            }
        }
    },
    # {
    #     "type": "function",
    #     "function": {
    #         "name": "check_purchase_eligibility",
    #         "description": "Determines if a medication can be purchased. It checks if the medication is Over-the-Counter (OTC) or requires a prescription. If it is OTC, no user ID is needed. If a prescription is required, it verifies if the specific user has one.",
    #         "parameters": {
    #             "type": "object",
    #             "properties": {
    #                 "medication_name": {
    #                     "type": "string",
    #                     "description": "The name of the medication to check."
    #                 },
    #                 "user_id": {
    #                     "type": "string",
    #                     "description": "The unique ID of the user (e.g., U1). This is optional. Only provide this if the user has explicitly stated their ID or if a previous check indicated it was required."
    #                 }
    #             },
    #             "required": [
    #                 "medication_name"
    #             ]
    #         }
    #     }
    # },

    {
        "type": "function",
        "function": {
            "name": "list_medications",
            "description": "List all medications available in the pharmacy.",
            "parameters": {
                "type": "object",
                "properties": {}
            }
        }
    }
]

TOOL_MAP = {
    "get_medication_info": get_medication_info,
    # "check_inventory": check_inventory,
    "search_inventory": search_inventory,
    "search_inventory_by_active_ingredient": search_inventory_by_active_ingredient,
    "get_all_prescriptions": get_all_prescriptions,
    "verify_prescription": verify_prescription,
    "get_medication_prescription_status": get_medication_prescription_status,
    "check_drug_interactions": check_drug_interactions,
    "list_medications": list_medications,
    # "check_purchase_eligibility": check_purchase_eligibility
}

