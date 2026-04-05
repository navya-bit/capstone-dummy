import logging
import asyncio
from functools import partial
from time import sleep
from fastapi import APIRouter, Depends, HTTPException
from src.api.models.request_models import ReviewRequest
from src.api.models.response_models import ReviewResponse
from src.api.dependencies import get_agent

router = APIRouter()
logger = logging.getLogger("legal_ai_copilot_api")

@router.post("/review", response_model=ReviewResponse)
async def review_clauses(request: ReviewRequest, agent=Depends(get_agent)):
    '''
    Takes a list of NDA clause texts and runs each through the agent pipeline for risk analysis.
    '''
    if not request.clauses or not isinstance(request.clauses, list):
        logger.error("No clauses provided in /api/review")
        raise HTTPException(status_code=400, detail="Clauses list cannot be empty.")
    results = []
    risk_summary = {"CRITICAL": 0, "HIGH": 0, "MEDIUM": 0, "LOW": 0}

    # Extremely slow rate limiting. We only allow 1 request at a time 
    # And we forcefully wait 10 seconds between them to bypass GROQ daily free tier limits!
    semaphore = asyncio.Semaphore(1)

    async def process_clause(clause):
        async with semaphore:
            query = f"Review this NDA clause and identify any risks: {clause}"
            try:
                loop = asyncio.get_event_loop()
                analysis = await loop.run_in_executor(
                    None, partial(agent.ask, query)
                )
                await asyncio.sleep(12)  # Delay between requests to not exhaust Groq limits
                return {"clause_text": clause, "analysis": analysis}
            except Exception as e:
                logger.error(f"Error processing clause in /api/review: {e}")
                return {"clause_text": clause, "analysis": "Error processing clause"}

    tasks = [process_clause(clause) for clause in request.clauses]
    completed_clauses = await asyncio.gather(*tasks)

    for item in completed_clauses:
        results.append(item)
        analysis = item["analysis"]
        for level in risk_summary.keys():
            if level in analysis:
                risk_summary[level] += 1

    response = ReviewResponse(
        total_clauses=len(request.clauses),
        results=results,
        risk_summary=risk_summary,
        session_id=request.session_id
    )
    logger.info(f"/api/review completed: {len(request.clauses)} clauses")
    return response
