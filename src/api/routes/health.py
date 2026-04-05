import logging
import os
from fastapi import APIRouter, Depends, HTTPException
from src.api.models.response_models import HealthResponse
from src.api.dependencies import get_agent

router = APIRouter()
logger = logging.getLogger("legal_ai_copilot_api")

@router.get("/health", response_model=HealthResponse)
async def health_check(agent=Depends(get_agent)):
    """
    Checks connectivity of all system components and returns their status.
    - Returns: HealthResponse
    Does not require agent to process a question. Fast (<500ms).
    """
    neo4j_status = "unavailable"
    chromadb_status = "unavailable"
    llm_status = "unavailable"
    contract_count = 0
    playbook_count = 0
    try:
        # Neo4j connectivity
        if hasattr(agent, 'graph_driver'):
            try:
                agent.graph_driver.verify_connectivity()
                neo4j_status = "connected"
            except Exception:
                neo4j_status = "unavailable"
        # ChromaDB collection counts
        if hasattr(agent, 'vector_collection') and agent.vector_collection is not None:
            try:
                contract_count = agent.vector_collection.count()
                playbook_count = agent.playbook_collection.count() if hasattr(agent, 'playbook_collection') and agent.playbook_collection is not None else 0
                chromadb_status = "connected"
            except Exception:
                chromadb_status = "unavailable"
        # LLM config
        if os.environ.get("GROQ_API_KEY"):
            llm_status = "ready"
        else:
            llm_status = "unavailable"
        status_str = "healthy" if all([
            neo4j_status == "connected",
            chromadb_status == "connected",
            llm_status == "ready"
        ]) else "degraded"
        response = HealthResponse(
            status=status_str,
            neo4j=neo4j_status,
            chromadb=chromadb_status,
            llm=llm_status,
            contract_count=contract_count,
            playbook_count=playbook_count
        )
        logger.info("/api/health success")
        return response
    except Exception as e:
        logger.error(f"Internal error in /api/health: {e}")
        raise HTTPException(status_code=500, detail=str(e) or "Internal server error.")
