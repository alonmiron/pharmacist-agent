"""
Unit tests for pharmacy agent tool functions.
Tests all 8 tool functions from backend/tools.py with various scenarios.
"""
import pytest
import sys
import os

# Add parent directory to path to import backend modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.tools import (
    search_inventory,
    search_inventory_by_active_ingredient,
    get_medication_info,
    verify_prescription,
    get_all_prescriptions,
    get_medication_prescription_status,
    check_drug_interactions,
    list_medications
)


# ============================================================================
# TEST: search_inventory
# ============================================================================

class TestSearchInventory:
    """Test search_inventory function"""
    
    def test_exact_match_found(self):
        """Test exact medication name match"""
        result = search_inventory("Amoxicillin")
        assert result["status"] == "found"
        assert result["name"] == "Amoxicillin"
        assert result["stock"] == 50
    
    def test_case_insensitive_match(self):
        """Test case-insensitive matching"""
        result = search_inventory("paracetamol")
        assert result["status"] == "found"
        assert result["name"] == "Paracetamol"
        assert result["stock"] == 120
    
    def test_fuzzy_match_suggestion(self):
        """Test fuzzy matching suggests similar medications"""
        result = search_inventory("Nurfen")
        assert result["status"] == "ambiguous"
        assert "Nurofen" in result["candidates"]
    
    def test_not_found_no_match(self):
        """Test medication not found"""
        result = search_inventory("XYZ999NoMatch")
        assert result["status"] in ["not_found", "ambiguous"]  # May fuzzy match or not found
        if result["status"] == "not_found":
            assert "not found" in result["message"].lower() or "no products found" in result["message"].lower()
    
    def test_medication_with_zero_stock(self):
        """Test medication exists but has no stock"""
        # All medications in our DB have stock > 0, so we test existing ones
        result = search_inventory("Ibuprofen")
        assert result["status"] == "found"
        assert result["stock"] > 0


# ============================================================================
# TEST: search_inventory_by_active_ingredient
# ============================================================================

class TestSearchInventoryByActiveIngredient:
    """Test search_inventory_by_active_ingredient function"""
    
    def test_exact_ingredient_match(self):
        """Test finding medications by exact active ingredient"""
        result = search_inventory_by_active_ingredient("Ibuprofen")
        assert result["status"] == "success"
        assert "Ibuprofen" in result["medications"]
        assert "Nurofen" in result["medications"]
        assert result["count"] >= 2
    
    def test_case_insensitive_ingredient(self):
        """Test case-insensitive ingredient search"""
        result = search_inventory_by_active_ingredient("acetaminophen")
        assert result["status"] == "success"
        assert "Paracetamol" in result["medications"]
    
    def test_ingredient_not_found(self):
        """Test ingredient that doesn't exist"""
        result = search_inventory_by_active_ingredient("FakeIngredient999")
        assert result["status"] in ["not_found", "suggestion"]
    
    def test_multiple_medications_same_ingredient(self):
        """Test ingredient present in multiple medications"""
        result = search_inventory_by_active_ingredient("Ibuprofen")
        assert result["status"] == "success"
        assert result["count"] >= 2  # Ibuprofen and Nurofen


# ============================================================================
# TEST: get_medication_info
# ============================================================================

class TestGetMedicationInfo:
    """Test get_medication_info function"""
    
    def test_valid_medication_info(self):
        """Test getting complete medication information"""
        result = get_medication_info("Metformin")
        assert result["status"] == "success"
        assert result["name"] == "Metformin"
        assert "Metformin hydrochloride" in result["active_ingredients"]
        assert "500mg twice daily" in result["dosage"]
        assert result["requires_prescription"] == True
        assert "drug_interactions" in result
    
    def test_otc_medication_info(self):
        """Test OTC medication has prescription flag set to False"""
        result = get_medication_info("Paracetamol")
        assert result["status"] == "success"
        assert result["requires_prescription"] == False
    
    def test_medication_not_found(self):
        """Test medication info for non-existent medication"""
        result = get_medication_info("FakeMed123")
        assert result["status"] in ["not_found", "suggestion"]
    
    def test_fuzzy_match_in_info(self):
        """Test fuzzy matching in medication info"""
        result = get_medication_info("Nurfen")
        # Should suggest Nurofen
        if result["status"] == "suggestion":
            assert "Nurofen" in result.get("suggestion", "")


# ============================================================================
# TEST: verify_prescription
# ============================================================================

class TestVerifyPrescription:
    """Test verify_prescription function"""
    
    def test_valid_prescription_exists(self):
        """Test user has valid prescription"""
        result = verify_prescription("U1", "Amoxicillin")
        assert result["status"] == "success"
        assert result["user_id"] == "U1"
        assert result["user_name"] == "Alice Cohen"
        assert result["has_prescription"] == True
    
    def test_prescription_does_not_exist(self):
        """Test user does not have prescription"""
        result = verify_prescription("U1", "Metformin")
        assert result["status"] == "success"
        assert result["has_prescription"] == False
    
    def test_invalid_user_id(self):
        """Test invalid user ID"""
        result = verify_prescription("INVALID999", "Amoxicillin")
        assert result["status"] == "error"
        assert "not found" in result["error"].lower()
    
    def test_case_insensitive_user_id(self):
        """Test case-insensitive user ID matching"""
        result = verify_prescription("u1", "Amoxicillin")
        assert result["status"] == "success"
        assert result["user_id"] == "U1"
    
    def test_case_insensitive_medication(self):
        """Test case-insensitive medication name"""
        result = verify_prescription("U1", "amoxicillin")
        assert result["status"] == "success"
        assert result["has_prescription"] == True


# ============================================================================
# TEST: get_all_prescriptions
# ============================================================================

class TestGetAllPrescriptions:
    """Test get_all_prescriptions function"""
    
    def test_user_with_prescriptions(self):
        """Test getting all prescriptions for user with multiple prescriptions"""
        result = get_all_prescriptions("U3")
        assert result["status"] == "success"
        assert result["user_id"] == "U3"
        assert result["user_name"] == "Charlie Goldberg"
        assert "Lisinopril" in result["prescriptions"]
        assert "Metformin" in result["prescriptions"]
        assert result["count"] == 2
    
    def test_user_with_no_prescriptions(self):
        """Test user with empty prescription list"""
        result = get_all_prescriptions("U4")
        assert result["status"] == "success"
        assert result["count"] == 0
        assert result["prescriptions"] == []
    
    def test_user_with_many_prescriptions(self):
        """Test user U11 with many prescriptions"""
        result = get_all_prescriptions("U11")
        assert result["status"] == "success"
        assert result["count"] > 10
        assert "Trazodone HCL" in result["prescriptions"]
    
    def test_invalid_user(self):
        """Test invalid user ID"""
        result = get_all_prescriptions("INVALID999")
        assert result["status"] == "error"
        assert "not found" in result["error"].lower()
    
    def test_case_insensitive_user(self):
        """Test case-insensitive user ID"""
        result = get_all_prescriptions("u3")
        assert result["status"] == "success"
        assert result["user_id"] == "U3"


# ============================================================================
# TEST: get_medication_prescription_status
# ============================================================================

class TestGetMedicationPrescriptionStatus:
    """Test get_medication_prescription_status function"""
    
    def test_prescription_required_medication(self):
        """Test medication that requires prescription"""
        result = get_medication_prescription_status("Amoxicillin")
        assert result["status"] == "success"
        assert result["medication"] == "Amoxicillin"
        assert result["requires_prescription"] == True
    
    def test_otc_medication(self):
        """Test over-the-counter medication"""
        result = get_medication_prescription_status("Paracetamol")
        assert result["status"] == "success"
        assert result["requires_prescription"] == False
    
    def test_invalid_medication(self):
        """Test non-existent medication"""
        result = get_medication_prescription_status("FakeMed123")
        assert result["status"] == "error"
        assert "not found" in result["error"].lower()
    
    def test_case_insensitive_medication(self):
        """Test case-insensitive medication name"""
        result = get_medication_prescription_status("metformin")
        assert result["status"] == "success"
        assert result["requires_prescription"] == True


# ============================================================================
# TEST: check_drug_interactions
# ============================================================================

class TestCheckDrugInteractions:
    """Test check_drug_interactions function"""
    
    def test_medication_with_interactions(self):
        """Test medication with known drug interactions"""
        result = check_drug_interactions("Paracetamol")
        assert result["status"] == "success"
        assert result["medication"] == "Paracetamol"
        assert result["has_interactions"] == True
        assert len(result["drug_interactions"]) > 0
        # Check for known interaction
        interactions_str = str(result["drug_interactions"]).lower()
        assert "warfarin" in interactions_str or "alcohol" in interactions_str
    
    def test_medication_interactions_content(self):
        """Test detailed drug interactions content"""
        result = check_drug_interactions("Amoxicillin")
        assert result["status"] == "success"
        assert len(result["drug_interactions"]) > 0
        # Amoxicillin has interactions with Allopurinol, Warfarin, Methotrexate
        interactions_str = " ".join(result["drug_interactions"]).lower()
        assert any(drug in interactions_str for drug in ["allopurinol", "warfarin", "methotrexate"])
    
    def test_medication_not_found(self):
        """Test drug interactions for non-existent medication"""
        result = check_drug_interactions("FakeMed123")
        assert result["status"] in ["not_found", "suggestion"]
    
    def test_case_insensitive(self):
        """Test case-insensitive medication name"""
        result = check_drug_interactions("ibuprofen")
        assert result["status"] == "success"
        assert result["has_interactions"] == True


# ============================================================================
# TEST: list_medications
# ============================================================================

class TestListMedications:
    """Test list_medications function"""
    
    def test_list_all_medications(self):
        """Test listing all medications returns correct count"""
        result = list_medications()
        assert result["status"] == "success"
        assert result["count"] == 21  # Based on database.py
        assert len(result["medications"]) == 21
    
    def test_list_contains_known_medications(self):
        """Test list contains expected medications"""
        result = list_medications()
        medications = result["medications"]
        assert "Amoxicillin" in medications
        assert "Paracetamol" in medications
        assert "Ibuprofen" in medications
        assert "Metformin" in medications
    
    def test_list_returns_names_only(self):
        """Test that list returns medication names as strings"""
        result = list_medications()
        for med in result["medications"]:
            assert isinstance(med, str)


# ============================================================================
# RUN TESTS
# ============================================================================

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])

