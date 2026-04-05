import logging
import asyncio
from functools import partial
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from src.api.models.request_models import QueryRequest
from src.api.models.response_models import QueryResponse
from src.api.dependencies import get_agent

router = APIRouter()
logger = logging.getLogger("legal_ai_copilot_api")

@router.post("/query", response_model=QueryResponse)
async def query(request: QueryRequest, agent=Depends(get_agent)):
    """
    Accepts a natural language legal question and returns the agent's full analysis.
    - Request body: QueryRequest
    - Response body: QueryResponse
    Handles rate limit errors (429), empty input (400), and all other errors (500).
    """
    if not request.question or not request.question.strip():
        logger.error("Empty question received in /api/query")
        raise HTTPException(status_code=400, detail="Question cannot be empty.")
    try:
        loop = asyncio.get_event_loop()
        answer = await loop.run_in_executor(
            None, partial(agent.ask, request.question)
        )
        response = QueryResponse(
            answer=answer,
            session_id=request.session_id,
            question=request.question,
            timestamp=datetime.utcnow().isoformat()
        )
        logger.info(f"/api/query success: {request.question}")
        return response
    except Exception as e:
        # Handle Groq rate limit error
        if "429" in str(e) or "rate limit" in str(e).lower():
            logger.error(f"Rate limit error in /api/query: {e}")
            raise HTTPException(
                status_code=429,
                detail="Rate limit reached. Please wait and retry."
            )
        logger.error(f"Internal error in /api/query: {e}")
        raise HTTPException(status_code=500, detail=str(e) or "Internal server error.")
