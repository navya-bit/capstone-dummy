"""
Tests for API routes using FastAPI TestClient with mocked LegalAgent.
These tests verify HTTP-layer behavior without requiring real databases.

Note: The app has a circular import (main.py <-> routes/*.py), so we
import the app lazily and use dependency overrides.
"""
import os
import sys
import io
import pytest
from unittest.mock import MagicMock, patch

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

# Must set GROQ_API_KEY before importing any src modules
os.environ.setdefault("GROQ_API_KEY", "test_key_for_unit_tests")


# ===========================================================================
# Fixtures
# ===========================================================================
@pytest.fixture
def mock_agent():
    """Create a mock LegalAgent with all methods needed by routes."""
    agent = MagicMock()
    agent.ask.return_value = "Mock analysis response with CRITICAL risk identified."
    agent.conversation_history = [
        {"question": "test q", "answer": "test a"}
    ]
    agent.get_contract_metadata.return_value = {
        "contract_id": "test_001",
        "basic_info": {
            "party_a": "Acme",
            "party_b": "Beta",
            "additional_parties": [],
            "effective_date": "2025-01-15",
            "jurisdiction": "Delaware",
            "deal_value_usd": 5000000.0,
        },
        "synthetic_business_context": {
            "deal_value_usd": 5000000.0,
            "outcome_summary": "Success",
        },
        "clause_mapping": [],
        "found_in": "train",
        "outcome_summary": "Success",
    }
    agent.graph_driver = MagicMock()
    agent.graph_driver.verify_connectivity.return_value = None
    agent.vector_collection = MagicMock()
    agent.vector_collection.count.return_value = 100
    agent.playbook_collection = MagicMock()
    agent.playbook_collection.count.return_value = 30
    return agent


@pytest.fixture
def client(mock_agent):
    """TestClient with mock agent dependency override."""
    # Import lazily to avoid circular import issues at collection time
    from src.api.main import app
    from src.api.dependencies import get_agent
    from fastapi.testclient import TestClient

    app.dependency_overrides[get_agent] = lambda: mock_agent
    with TestClient(app, raise_server_exceptions=False) as c:
        yield c
    app.dependency_overrides.clear()


# ===========================================================================
# /api/query
# ===========================================================================
class TestQueryRoute:
    def test_query_success(self, client, mock_agent):
        resp = client.post("/api/query", json={
            "question": "What are the risks in this NDA?"
        })
        assert resp.status_code == 200
        data = resp.json()
        assert "answer" in data
        assert data["question"] == "What are the risks in this NDA?"
        assert data["session_id"] == "default"
        assert "timestamp" in data

    def test_query_empty_question(self, client):
        resp = client.post("/api/query", json={"question": ""})
        assert resp.status_code == 400

    def test_query_whitespace_only(self, client):
        resp = client.post("/api/query", json={"question": "   "})
        assert resp.status_code == 400

    def test_query_custom_session_id(self, client, mock_agent):
        resp = client.post("/api/query", json={
            "question": "test",
            "session_id": "custom_session"
        })
        assert resp.status_code == 200
        assert resp.json()["session_id"] == "custom_session"


# ===========================================================================
# /api/upload
# ===========================================================================
class TestUploadRoute:
    def test_upload_txt_file(self, client):
        nda_text = (
            "Section 1. Definitions\n"
            "Confidential Information means all proprietary data, trade secrets, "
            "business plans, financial records, technology specifications, and "
            "any other information marked as confidential by the disclosing party.\n\n"
            "Section 2. Term and Duration\n"
            "This agreement shall remain in effect for a period of five (5) years "
            "from the effective date, unless terminated earlier by mutual consent.\n"
        )
        resp = client.post(
            "/api/upload",
            files={"file": ("test_contract.txt", io.BytesIO(nda_text.encode()), "text/plain")}
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["filename"] == "test_contract.txt"
        assert data["clauses_extracted"] >= 0
        assert "message" in data

    def test_upload_invalid_extension(self, client):
        resp = client.post(
            "/api/upload",
            files={"file": ("test.docx", io.BytesIO(b"hello"), "application/octet-stream")}
        )
        assert resp.status_code == 400

    def test_upload_empty_txt(self, client):
        resp = client.post(
            "/api/upload",
            files={"file": ("empty.txt", io.BytesIO(b""), "text/plain")}
        )
        assert resp.status_code == 200
        assert resp.json()["clauses_extracted"] == 0


# ===========================================================================
# /api/review
# ===========================================================================
class TestReviewRoute:
    def test_review_success(self, client, mock_agent):
        resp = client.post("/api/review", json={
            "clauses": [
                "The receiving party shall use commercially reasonable efforts.",
                "This agreement shall be governed by legal systems of Mars."
            ]
        })
        assert resp.status_code == 200
        data = resp.json()
        assert data["total_clauses"] == 2
        assert len(data["results"]) == 2
        assert "risk_summary" in data

    def test_review_empty_clauses(self, client):
        resp = client.post("/api/review", json={"clauses": []})
        assert resp.status_code == 400

    def test_review_no_clauses_field(self, client):
        resp = client.post("/api/review", json={})
        assert resp.status_code == 422  # Pydantic validation error


class TestReportRoute:
    def test_report_generation(self, client):
        resp = client.post("/api/report", json={
            "review_results": [
                {
                    "clause_text": "Section 1. Confidential Information.",
                    "analysis": "CRITICAL risk found due to overly broad definition."
                }
            ],
            "risk_summary": {
                "CRITICAL": 1,
                "HIGH": 0,
                "MEDIUM": 0,
                "LOW": 0
            },
            "total_clauses": 1,
            "filename": "test_report"
        })
        assert resp.status_code == 200
        assert resp.headers["content-type"] == "application/pdf"
        assert resp.content[:4] == b"%PDF"


# ===========================================================================
# /api/contract/{contract_id}
# ===========================================================================
class TestContractRoute:
    def test_contract_found(self, client, mock_agent):
        resp = client.get("/api/contract/test_001")
        assert resp.status_code == 200
        data = resp.json()
        assert data["contract_id"] == "test_001"
        assert data["party_a"] == "Acme"

    def test_contract_not_found(self, client, mock_agent):
        mock_agent.get_contract_metadata.return_value = None
        resp = client.get("/api/contract/nonexistent_999")
        assert resp.status_code == 404


# ===========================================================================
# /api/history
# ===========================================================================
class TestHistoryRoute:
    def test_get_history(self, client, mock_agent):
        resp = client.get("/api/history")
        assert resp.status_code == 200
        data = resp.json()
        assert data["total_turns"] == 1
        assert len(data["turns"]) == 1

    def test_delete_history(self, client, mock_agent):
        resp = client.delete("/api/history")
        assert resp.status_code == 200
        assert "cleared" in resp.json()["message"].lower()
        assert mock_agent.conversation_history == []


# ===========================================================================
# /api/health
# ===========================================================================
class TestHealthRoute:
    def test_health_check(self, client, mock_agent):
        resp = client.get("/api/health")
        assert resp.status_code == 200
        data = resp.json()
        assert "status" in data
        assert "neo4j" in data
        assert "chromadb" in data
        assert "llm" in data
