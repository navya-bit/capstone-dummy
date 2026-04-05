"""
Tests for metadata file integrity — validates the actual project data files.
"""
import os
import sys
import json
import pytest

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

METADATA_TRAIN = os.path.join(PROJECT_ROOT, "data", "metadata", "train")
METADATA_TEST  = os.path.join(PROJECT_ROOT, "data", "metadata", "test")
PLAYBOOK_PATH  = os.path.join(PROJECT_ROOT, "data", "playbook", "playbookv1.3.json")


# ===========================================================================
# Data folders exist
# ===========================================================================
class TestDataFoldersExist:
    def test_train_folder_exists(self):
        assert os.path.isdir(METADATA_TRAIN), f"Train folder not found: {METADATA_TRAIN}"

    def test_test_folder_exists(self):
        assert os.path.isdir(METADATA_TEST), f"Test folder not found: {METADATA_TEST}"

    def test_playbook_exists(self):
        assert os.path.isfile(PLAYBOOK_PATH), f"Playbook not found: {PLAYBOOK_PATH}"

    def test_train_not_empty(self):
        files = [f for f in os.listdir(METADATA_TRAIN) if f.endswith(".json")]
        assert len(files) > 0, "Train folder is empty"

    def test_test_not_empty(self):
        files = [f for f in os.listdir(METADATA_TEST) if f.endswith(".json")]
        assert len(files) > 0, "Test folder is empty"


# ===========================================================================
# Metadata JSON structure (sample check)
# ===========================================================================
class TestMetadataStructure:
    @pytest.fixture
    def sample_train_files(self):
        files = sorted(f for f in os.listdir(METADATA_TRAIN) if f.endswith(".json"))
        # Check first 5 files
        return files[:5]

    def test_train_files_valid_json(self, sample_train_files):
        for filename in sample_train_files:
            filepath = os.path.join(METADATA_TRAIN, filename)
            with open(filepath, "r") as f:
                data = json.load(f)
            assert isinstance(data, dict), f"{filename} is not a JSON object"

    def test_train_files_have_basic_info(self, sample_train_files):
        for filename in sample_train_files:
            filepath = os.path.join(METADATA_TRAIN, filename)
            with open(filepath, "r") as f:
                data = json.load(f)
            assert "basic_info" in data, f"{filename} missing 'basic_info'"
            bi = data["basic_info"]
            assert "party_a" in bi, f"{filename} missing 'party_a'"
            assert "party_b" in bi, f"{filename} missing 'party_b'"

    def test_train_files_have_clause_mapping(self, sample_train_files):
        for filename in sample_train_files:
            filepath = os.path.join(METADATA_TRAIN, filename)
            with open(filepath, "r") as f:
                data = json.load(f)
            assert "clause_mapping" in data, f"{filename} missing 'clause_mapping'"
            assert isinstance(data["clause_mapping"], list), (
                f"{filename} 'clause_mapping' is not a list"
            )

    def test_clause_mapping_entries_have_required_fields(self, sample_train_files):
        for filename in sample_train_files:
            filepath = os.path.join(METADATA_TRAIN, filename)
            with open(filepath, "r") as f:
                data = json.load(f)
            for i, clause in enumerate(data.get("clause_mapping", [])):
                assert "clause_type" in clause, (
                    f"{filename} clause[{i}] missing 'clause_type'"
                )
                assert "risk_level" in clause, (
                    f"{filename} clause[{i}] missing 'risk_level'"
                )


# ===========================================================================
# Playbook structure
# ===========================================================================
class TestPlaybookStructure:
    @pytest.fixture
    def playbook(self):
        with open(PLAYBOOK_PATH, "r") as f:
            return json.load(f)

    def test_has_clauses_key(self, playbook):
        assert "clauses" in playbook
        assert isinstance(playbook["clauses"], list)

    def test_clauses_not_empty(self, playbook):
        assert len(playbook["clauses"]) > 0

    def test_each_clause_has_name(self, playbook):
        for c in playbook["clauses"]:
            assert "clause_name" in c, f"Clause missing 'clause_name': {c.keys()}"

    def test_each_clause_has_metadata(self, playbook):
        for c in playbook["clauses"]:
            assert "metadata" in c, f"Clause '{c.get('clause_name')}' missing 'metadata'"
            assert "clause_type" in c["metadata"]

    def test_standard_positions_have_id_and_text(self, playbook):
        for c in playbook["clauses"]:
            std = c.get("standard_position", {})
            if std and std.get("id") and std["id"] != "N/A":
                assert "text" in std, (
                    f"Clause '{c['clause_name']}' standard_position has id but no text"
                )

    def test_red_flags_have_required_fields(self, playbook):
        for c in playbook["clauses"]:
            for rf in c.get("red_flags", []):
                assert "id" in rf, f"Red flag missing 'id' in clause '{c['clause_name']}'"
                assert "severity" in rf, f"Red flag '{rf.get('id')}' missing 'severity'"
                assert "description" in rf, f"Red flag '{rf.get('id')}' missing 'description'"
