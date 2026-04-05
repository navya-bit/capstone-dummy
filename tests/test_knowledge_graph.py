"""
Tests for build_knowledge_graph.py — pure utility functions and ID corrections.
These tests do NOT require Neo4j to be running.
"""
import os
import sys
import pytest

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

from src.build_knowledge_graph import (
    correct_match_id,
    ID_CORRECTIONS,
    VALID_PLAYBOOK_IDS,
    TYPE_MAPPER,
)


# ===========================================================================
# correct_match_id() — Knowledge Graph version
# ===========================================================================
class TestKGCorrectMatchId:
    def test_valid_id_passes_through(self):
        for valid_id in VALID_PLAYBOOK_IDS:
            assert correct_match_id(valid_id) == valid_id

    def test_known_corrections(self):
        assert correct_match_id("NON_SOL_100") == "UNR_RF_01"
        assert correct_match_id("CI_DEF_RF_01") == "CI_DEF_101"
        assert correct_match_id("COMP_DISC_100") == "UNR_RF_01"
        assert correct_match_id("GOV_RF_00") == "GOV_RF_01"

    def test_none_returns_unknown(self):
        assert correct_match_id(None) == "UNKNOWN"

    def test_empty_returns_unknown(self):
        assert correct_match_id("") == "UNKNOWN"

    def test_arbitrary_returns_unknown(self):
        assert correct_match_id("ZZZZ_999") == "UNKNOWN"

    def test_corrections_map_to_valid(self):
        """Every corrected ID must be a valid playbook ID."""
        for raw_id, corrected_id in ID_CORRECTIONS.items():
            assert corrected_id in VALID_PLAYBOOK_IDS, (
                f"KG ID_CORRECTIONS['{raw_id}'] = '{corrected_id}' is invalid"
            )


# ===========================================================================
# TYPE_MAPPER — KG version should match VDB version
# ===========================================================================
class TestKGTypeMapper:
    def test_expected_keys(self):
        expected = [
            "confidentiality", "duration", "governing_law",
            "return_destruction", "exclusions", "use",
            "affiliates", "boilerplate", "default_handler"
        ]
        for key in expected:
            assert key in TYPE_MAPPER, f"KG TYPE_MAPPER missing '{key}'"

    def test_kg_and_vdb_type_mappers_match(self):
        """TYPE_MAPPER in build_knowledge_graph.py and VectorDatabaseBuilder.py should be identical."""
        from src.VectorDatabaseBuilder import TYPE_MAPPER as VDB_TYPE_MAPPER
        assert TYPE_MAPPER == VDB_TYPE_MAPPER, (
            "TYPE_MAPPER mismatch between build_knowledge_graph.py and VectorDatabaseBuilder.py"
        )


# ===========================================================================
# VALID_PLAYBOOK_IDS — consistency between KG and VDB
# ===========================================================================
class TestKGPlaybookIdsConsistency:
    def test_kg_and_vdb_valid_ids_match(self):
        from src.VectorDatabaseBuilder import VALID_PLAYBOOK_IDS as VDB_IDS
        assert VALID_PLAYBOOK_IDS == VDB_IDS, (
            "VALID_PLAYBOOK_IDS mismatch between build_knowledge_graph.py and VectorDatabaseBuilder.py"
        )

    def test_kg_and_vdb_corrections_match(self):
        from src.VectorDatabaseBuilder import ID_CORRECTIONS as VDB_CORRECTIONS
        # KG may have duplicate keys (Python dict keeps last), so we compare resolved values
        for key in VDB_CORRECTIONS:
            assert key in ID_CORRECTIONS, (
                f"VDB ID_CORRECTIONS key '{key}' missing from KG ID_CORRECTIONS"
            )
            assert ID_CORRECTIONS[key] == VDB_CORRECTIONS[key], (
                f"Mismatch for '{key}': KG={ID_CORRECTIONS[key]}, VDB={VDB_CORRECTIONS[key]}"
            )
