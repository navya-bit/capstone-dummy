from pydantic import BaseModel
from typing import List, Dict

class QueryResponse(BaseModel):
    """
    Response model for /api/query endpoint.
    - answer: Full agent response text
    - session_id: Session identifier
    - question: The original question
    - timestamp: ISO format datetime
    """
    answer: str
    session_id: str
    question: str
    timestamp: str

class ContractMetadataResponse(BaseModel):
    """
    Response model for /api/contract/{id} endpoint.
    """
    contract_id: str
    party_a: str
    party_b: str
    additional_parties: List[str]
    effective_date: str
    jurisdiction: str
    deal_value_usd: float
    outcome_summary: str
    clause_mapping: List[Dict]
    found_in: str

class HealthResponse(BaseModel):
    """
    Response model for /api/health endpoint.
    """
    status: str
    neo4j: str
    chromadb: str
    llm: str
    contract_count: int
    playbook_count: int

class HistoryResponse(BaseModel):
    """
    Response model for /api/history endpoint.
    """
    session_id: str
    turns: List[Dict]
    total_turns: int

class UploadResponse(BaseModel):
    """
    Response model for /api/upload endpoint.
    """
    filename: str
    clauses_extracted: int
    clauses: List[Dict]
    message: str

class ReviewResponse(BaseModel):
    """
    Response model for /api/review endpoint.
    """
    total_clauses: int
    results: List[Dict]
    risk_summary: Dict
    session_id: str
