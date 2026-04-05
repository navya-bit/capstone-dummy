from pydantic import BaseModel
from typing import List

class QueryRequest(BaseModel):
    """
    Request model for /api/query endpoint.
    - question: The lawyer's natural language question
    - session_id: For future multi-session support (default: "default")
    """
    question: str
    session_id: str = "default"

class ReviewRequest(BaseModel):
    """
    Request model for /api/review endpoint.
    - clauses: List of extracted clause texts
    - session_id: For future multi-session support (default: "default")
    """
    clauses: List[str]
    session_id: str = "default"

class ReportRequest(BaseModel):
    """
    Request model for /api/report endpoint.
    - review_results: List of clause review results
    - risk_summary: Risk counts by severity
    - total_clauses: Number of clauses reviewed
    - filename: Optional report filename prefix
    """
    review_results: List[dict]
    risk_summary: dict
    total_clauses: int
    filename: str = "nda_review_report"
