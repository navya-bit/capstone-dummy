"""
Shared fixtures and configuration for the Legal AI Co-Pilot test suite.
"""
import os
import sys
import json
import pytest
import tempfile

# Ensure src is importable
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
METADATA_TRAIN = os.path.join(PROJECT_ROOT, "data", "metadata", "train")
METADATA_TEST  = os.path.join(PROJECT_ROOT, "data", "metadata", "test")
PLAYBOOK_PATH  = os.path.join(PROJECT_ROOT, "data", "playbook", "playbookv1.3.json")


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------
@pytest.fixture
def sample_metadata():
    """Return a representative contract metadata dict for testing."""
    return {
        "contract_id": "test_contract_001",
        "filename": "test_contract_001_metadata.json",
        "basic_info": {
            "party_a": "Acme Corp",
            "party_b": "Beta Inc",
            "additional_parties": ["Gamma LLC"],
            "effective_date": "2025-01-15",
            "jurisdiction": "Delaware"
        },
        "synthetic_business_context": {
            "deal_value_usd": 5000000,
            "outcome_summary": "Deal completed successfully"
        },
        "clause_mapping": [
            {
                "clause_type": "confidentiality",
                "risk_level": "MEDIUM",
                "playbook_match_id": "CI_DEF_100",
                "analysis_summary": "Standard confidentiality definition with minor gaps."
            },
            {
                "clause_type": "duration",
                "risk_level": "HIGH",
                "playbook_match_id": "TERM_RF_01",
                "analysis_summary": "No explicit duration cap — perpetual obligation risk."
            }
        ]
    }


@pytest.fixture
def tmp_metadata_folder(sample_metadata):
    """Create a temporary folder containing a sample metadata JSON file."""
    with tempfile.TemporaryDirectory() as tmpdir:
        filepath = os.path.join(tmpdir, f"{sample_metadata['contract_id']}.json")
        with open(filepath, "w") as f:
            json.dump(sample_metadata, f)
        yield tmpdir


@pytest.fixture
def sample_nda_text():
    """Return a sample NDA contract text for upload/splitting tests."""
    return """
    NON-DISCLOSURE AGREEMENT

    Section 1. Definitions
    "Confidential Information" shall mean all information, whether written, oral,
    or electronic, disclosed by the Disclosing Party to the Receiving Party,
    including but not limited to trade secrets, business plans, financial data,
    and any technical or scientific information. Information disclosed orally shall
    be confirmed in writing within thirty (30) days.

    Section 2. Term and Duration
    This Agreement shall be effective from the date first written above and shall
    continue for a period of three (3) years unless terminated earlier. The
    obligations of confidentiality shall survive the expiration of this Agreement
    for an additional two (2) years.

    Section 3. Governing Law and Jurisdiction
    This Agreement shall be governed by and construed in accordance with the laws
    of the State of Delaware, without regard to conflicts of law principles. Any
    disputes shall be resolved in the courts of Delaware.

    Section 4. Return or Destruction of Information
    Upon termination of this Agreement, the Receiving Party shall promptly return
    or destroy all Confidential Information and provide written certification of
    such destruction.

    Section 5. Exclusions from Confidentiality
    The obligations of confidentiality shall not apply to information that: (a) is
    or becomes publicly available; (b) was known to the Receiving Party prior to
    disclosure; (c) is independently developed by the Receiving Party; or (d) is
    disclosed pursuant to a court order.

    Section 6. Permitted Use
    The Receiving Party shall use the Confidential Information solely for the
    purpose of evaluating a potential business relationship between the parties.

    Section 7. Affiliates and Subsidiaries
    The Receiving Party may disclose Confidential Information to its affiliates
    and subsidiaries, provided they are bound by obligations no less restrictive
    than those in this Agreement.
    """
