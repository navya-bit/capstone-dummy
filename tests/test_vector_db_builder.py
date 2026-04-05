"""
Tests for VectorDatabaseBuilder — pure utility functions and ID corrections.
These tests do NOT require ChromaDB to be running.
"""
import os
import sys
import pytest

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

from src.VectorDatabaseBuilder import (
    correct_match_id,
    safe_str,
    safe_float,
    ID_CORRECTIONS,
    VALID_PLAYBOOK_IDS,
    TYPE_MAPPER,
)


# ===========================================================================
# correct_match_id()
# ===========================================================================
class TestCorrectMatchId:
    def test_valid_id_passes_through(self):
        for valid_id in ["CI_DEF_100", "TERM_100", "GOV_RF_01", "UNR_RF_01"]:
            assert correct_match_id(valid_id) == valid_id

    def test_known_correction(self):
        """Hallucinated IDs should be remapped to valid ones."""
        assert correct_match_id("NON_SOL_100") == "UNR_RF_01"
        assert correct_match_id("STND_100") == "UNR_RF_01"
        assert correct_match_id("CI_DEF_RF_01") == "CI_DEF_101"
        assert correct_match_id("PURP_100") == "USE_100"
        assert correct_match_id("RESID_101") == "EXCL_RF_01"

    def test_comp_disc_100_fix(self):
        """FIX 1: COMP_DISC_100 must map to UNR_RF_01."""
        assert correct_match_id("COMP_DISC_100") == "UNR_RF_01"

    def test_none_returns_unknown(self):
        assert correct_match_id(None) == "UNKNOWN"

    def test_empty_returns_unknown(self):
        assert correct_match_id("") == "UNKNOWN"

    def test_totally_unknown_returns_unknown(self):
        assert correct_match_id("TOTALLY_FAKE_999") == "UNKNOWN"

    def test_all_corrections_produce_valid_ids(self):
        """Every corrected ID in ID_CORRECTIONS must map to a VALID_PLAYBOOK_IDS member."""
        for raw_id, corrected_id in ID_CORRECTIONS.items():
            assert corrected_id in VALID_PLAYBOOK_IDS, (
                f"ID_CORRECTIONS['{raw_id}'] = '{corrected_id}' "
                f"is not in VALID_PLAYBOOK_IDS"
            )

    def test_gov_rf_00_correction(self):
        assert correct_match_id("GOV_RF_00") == "GOV_RF_01"

    def test_ret_corrections(self):
        assert correct_match_id("RET_100") == "RETURN_100"
        assert correct_match_id("RET_101") == "RETURN_101"
        assert correct_match_id("RET_102") == "RETURN_101"


# ===========================================================================
# safe_str()
# ===========================================================================
class TestSafeStr:
    def test_normal_string(self):
        assert safe_str("hello") == "hello"

    def test_none_returns_default(self):
        assert safe_str(None) == "Unknown"

    def test_custom_default(self):
        assert safe_str(None, default="N/A") == "N/A"

    def test_empty_string_returns_default(self):
        assert safe_str("") == "Unknown"

    def test_whitespace_only_returns_default(self):
        assert safe_str("   ") == "Unknown"

    def test_strips_whitespace(self):
        assert safe_str("  hello  ") == "hello"

    def test_integer_converted(self):
        assert safe_str(42) == "42"

    def test_float_converted(self):
        assert safe_str(3.14) == "3.14"


# ===========================================================================
# safe_float() — VectorDatabaseBuilder version
# ===========================================================================
class TestSafeFloatVDB:
    def test_valid(self):
        assert safe_float(42) == 42.0
        assert safe_float("100.5") == 100.5

    def test_invalid(self):
        assert safe_float(None) == 0.0
        assert safe_float("abc") == 0.0

    def test_custom_default(self):
        assert safe_float(None, default=-1.0) == -1.0


# ===========================================================================
# TYPE_MAPPER completeness
# ===========================================================================
class TestTypeMapper:
    def test_expected_keys(self):
        expected_keys = [
            "confidentiality", "duration", "governing_law",
            "return_destruction", "exclusions", "use",
            "affiliates", "boilerplate", "default_handler"
        ]
        for key in expected_keys:
            assert key in TYPE_MAPPER, f"Missing expected key '{key}' in TYPE_MAPPER"

    def test_values_are_nonempty_strings(self):
        for key, value in TYPE_MAPPER.items():
            assert isinstance(value, str), f"TYPE_MAPPER['{key}'] is not a string"
            assert len(value) > 0, f"TYPE_MAPPER['{key}'] is empty"


# ===========================================================================
# VALID_PLAYBOOK_IDS consistency
# ===========================================================================
class TestValidPlaybookIds:
    def test_minimum_expected_ids(self):
        """Verify key playbook IDs are present."""
        must_have = [
            "CI_DEF_100", "CI_DEF_101", "TERM_100", "TERM_101",
            "GOV_100", "GOV_101", "RETURN_100", "RETURN_101",
            "EXCL_100", "EXCL_101", "USE_100", "USE_101",
            "AFFL_100", "AFFL_101", "UNR_RF_01", "UNKNOWN"
        ]
        for pid in must_have:
            assert pid in VALID_PLAYBOOK_IDS, f"'{pid}' missing from VALID_PLAYBOOK_IDS"

    def test_is_a_set(self):
        assert isinstance(VALID_PLAYBOOK_IDS, set)
