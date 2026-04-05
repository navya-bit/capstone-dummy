"""
Tests for Pydantic request and response models.
"""
import os
import sys
import pytest

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

from src.api.models.request_models import QueryRequest, ReviewRequest
from src.api.models.response_models import (
    QueryResponse,
    ContractMetadataResponse,
    HealthResponse,
    HistoryResponse,
    UploadResponse,
    ReviewResponse,
)


# ===========================================================================
# Request Models
# ===========================================================================
class TestQueryRequest:
    def test_valid(self):
        qr = QueryRequest(question="What are the risks?")
        assert qr.question == "What are the risks?"
        assert qr.session_id == "default"

    def test_custom_session_id(self):
        qr = QueryRequest(question="test", session_id="sess_123")
        assert qr.session_id == "sess_123"

    def test_missing_question_raises(self):
        with pytest.raises(Exception):
            QueryRequest()


class TestReviewRequest:
    def test_valid(self):
        rr = ReviewRequest(clauses=["clause 1", "clause 2"])
        assert len(rr.clauses) == 2
        assert rr.session_id == "default"

    def test_empty_list(self):
        rr = ReviewRequest(clauses=[])
        assert rr.clauses == []

    def test_missing_clauses_raises(self):
        with pytest.raises(Exception):
            ReviewRequest()


# ===========================================================================
# Response Models
# ===========================================================================
class TestQueryResponse:
    def test_valid(self):
        resp = QueryResponse(
            answer="Analysis result",
            session_id="default",
            question="What risks?",
            timestamp="2025-01-15T00:00:00"
        )
        assert resp.answer == "Analysis result"
        assert resp.timestamp == "2025-01-15T00:00:00"


class TestContractMetadataResponse:
    def test_valid(self):
        resp = ContractMetadataResponse(
            contract_id="test_001",
            party_a="Acme",
            party_b="Beta",
            additional_parties=["Gamma"],
            effective_date="2025-01-15",
            jurisdiction="Delaware",
            deal_value_usd=5000000.0,
            outcome_summary="Success",
            clause_mapping=[{"type": "confidentiality", "risk": "LOW"}],
            found_in="train"
        )
        assert resp.deal_value_usd == 5000000.0
        assert len(resp.additional_parties) == 1

    def test_empty_additional_parties(self):
        resp = ContractMetadataResponse(
            contract_id="test",
            party_a="A",
            party_b="B",
            additional_parties=[],
            effective_date="",
            jurisdiction="",
            deal_value_usd=0.0,
            outcome_summary="",
            clause_mapping=[],
            found_in="test"
        )
        assert resp.additional_parties == []


class TestHealthResponse:
    def test_valid(self):
        resp = HealthResponse(
            status="healthy",
            neo4j="connected",
            chromadb="connected",
            llm="ready",
            contract_count=100,
            playbook_count=30
        )
        assert resp.status == "healthy"

    def test_degraded(self):
        resp = HealthResponse(
            status="degraded",
            neo4j="unavailable",
            chromadb="connected",
            llm="ready",
            contract_count=0,
            playbook_count=0
        )
        assert resp.status == "degraded"


class TestHistoryResponse:
    def test_valid(self):
        resp = HistoryResponse(
            session_id="default",
            turns=[{"question": "q1", "answer": "a1"}],
            total_turns=1
        )
        assert resp.total_turns == 1

    def test_empty_history(self):
        resp = HistoryResponse(
            session_id="default",
            turns=[],
            total_turns=0
        )
        assert resp.turns == []


class TestUploadResponse:
    def test_valid(self):
        resp = UploadResponse(
            filename="contract.pdf",
            clauses_extracted=5,
            clauses=[{"clause_type": "Confidential", "text": "...", "char_count": 100}],
            message="OK"
        )
        assert resp.clauses_extracted == 5


class TestReviewResponse:
    def test_valid(self):
        resp = ReviewResponse(
            total_clauses=3,
            results=[{"clause_text": "c1", "analysis": "ok"}],
            risk_summary={"CRITICAL": 0, "HIGH": 1, "MEDIUM": 1, "LOW": 1},
            session_id="default"
        )
        assert resp.total_clauses == 3
        assert resp.risk_summary["HIGH"] == 1
