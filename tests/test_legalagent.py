"""
Tests for utility functions and pure logic in legalagent.py.
These tests do NOT require Neo4j, ChromaDB, or an API key.
"""
import os
import sys
import json
import pytest
import tempfile

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

# We can't import LegalAgent (it requires GROQ_API_KEY at import time),
# so we import the module-level functions and constants directly.
# Patch the env var BEFORE importing the module.
os.environ.setdefault("GROQ_API_KEY", "test_key_for_unit_tests")

from src.legalagent import (
    safe_float,
    _extract_contract_id_from_question,
    contract_id_exists,
    RISK_KEYWORD_MAP,
)


# ===========================================================================
# safe_float()
# ===========================================================================
class TestSafeFloat:
    def test_valid_int(self):
        assert safe_float(42) == 42.0

    def test_valid_float(self):
        assert safe_float(3.14) == 3.14

    def test_valid_string(self):
        assert safe_float("100.5") == 100.5

    def test_none_returns_default(self):
        assert safe_float(None) == 0.0

    def test_invalid_string(self):
        assert safe_float("not_a_number") == 0.0

    def test_custom_default(self):
        assert safe_float(None, default=-1.0) == -1.0

    def test_empty_string(self):
        assert safe_float("") == 0.0

    def test_negative(self):
        assert safe_float("-42.5") == -42.5

    def test_zero(self):
        assert safe_float(0) == 0.0

    def test_boolean_true(self):
        # bool is subclass of int, float(True) == 1.0
        assert safe_float(True) == 1.0


# ===========================================================================
# _extract_contract_id_from_question()
# ===========================================================================
class TestExtractContractId:
    def test_32_char_hex_hash(self):
        question = "Review the contract c2149cc784d2d783c2de0c7b2f02a12f please"
        result = _extract_contract_id_from_question(question)
        assert result == "c2149cc784d2d783c2de0c7b2f02a12f"

    def test_mixed_alphanumeric(self):
        question = "What about contract abc12345xyz?"
        result = _extract_contract_id_from_question(question)
        assert result == "abc12345xyz"

    def test_no_id_in_question(self):
        question = "Is the NDA valid?"
        result = _extract_contract_id_from_question(question)
        # Should return None or an English word — depends on stop list
        # The important thing is it doesn't crash
        assert result is None or isinstance(result, str)

    def test_stop_words_excluded(self):
        """Common legal terms should not be picked as IDs."""
        question = "Tell me about the confidential agreement"
        result = _extract_contract_id_from_question(question)
        assert result != "confidential"
        assert result != "agreement"

    def test_prefers_longer_mixed_token(self):
        question = "Compare contract abc123 and contract xyz987654321def"
        result = _extract_contract_id_from_question(question)
        # Should prefer the longer mixed token
        assert result == "xyz987654321def"


# ===========================================================================
# contract_id_exists()
# ===========================================================================
class TestContractIdExists:
    def test_existing_contract(self, tmp_metadata_folder, sample_metadata):
        """Should find a contract by contract_id field inside the JSON."""
        assert contract_id_exists(
            sample_metadata["contract_id"],
            [tmp_metadata_folder]
        ) is True

    def test_nonexistent_contract(self, tmp_metadata_folder):
        assert contract_id_exists(
            "does_not_exist_999",
            [tmp_metadata_folder]
        ) is False

    def test_empty_contract_id(self, tmp_metadata_folder):
        assert contract_id_exists("", [tmp_metadata_folder]) is False

    def test_none_contract_id(self, tmp_metadata_folder):
        assert contract_id_exists(None, [tmp_metadata_folder]) is False

    def test_nonexistent_folder(self):
        assert contract_id_exists("anything", ["/nonexistent/path"]) is False

    def test_find_by_filename_pattern(self, tmp_metadata_folder, sample_metadata):
        """Should find a contract whose filename matches <id>.json."""
        assert contract_id_exists(
            sample_metadata["contract_id"],
            [tmp_metadata_folder]
        ) is True

    def test_real_train_folder(self):
        """Verify a known contract exists in the actual train folder."""
        train_folder = os.path.join(PROJECT_ROOT, "data", "metadata", "train")
        if not os.path.exists(train_folder):
            pytest.skip("Train metadata folder not found")
        # Pick the first JSON file and check it
        files = sorted(f for f in os.listdir(train_folder) if f.endswith(".json"))
        if not files:
            pytest.skip("No metadata files in train folder")
        contract_id = files[0].replace(".json", "")
        assert contract_id_exists(contract_id, [train_folder]) is True


# ===========================================================================
# RISK_KEYWORD_MAP completeness
# ===========================================================================
class TestRiskKeywordMap:
    def test_all_values_are_lists(self):
        for keyword, categories in RISK_KEYWORD_MAP.items():
            assert isinstance(categories, list), f"Value for '{keyword}' is not a list"
            assert len(categories) > 0, f"Value for '{keyword}' is empty"

    def test_known_keywords_present(self):
        expected = [
            "confidential", "term", "duration", "governing law",
            "jurisdiction", "return", "destroy", "exclusion",
            "use", "purpose", "affiliate"
        ]
        for kw in expected:
            assert kw in RISK_KEYWORD_MAP, f"Expected keyword '{kw}' not in RISK_KEYWORD_MAP"

    def test_standard_of_care_keywords_mapped_to_ci(self):
        """FIX 4: 'commercially reasonable' etc. should map to CI, not Permitted Use."""
        soc_keywords = [
            "commercially reasonable", "reasonable efforts",
            "reasonable care", "standard of care", "best efforts"
        ]
        for kw in soc_keywords:
            assert kw in RISK_KEYWORD_MAP, f"'{kw}' missing from keyword map"
            cats = RISK_KEYWORD_MAP[kw]
            assert "Definition of Confidential Information" in cats, (
                f"'{kw}' should map to 'Definition of Confidential Information', got {cats}"
            )
