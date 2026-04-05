import logging
from fastapi import APIRouter, Depends, HTTPException
from src.api.models.response_models import ContractMetadataResponse
from src.api.dependencies import get_agent

router = APIRouter()
logger = logging.getLogger("legal_ai_copilot_api")

@router.get("/contract/{contract_id}", response_model=ContractMetadataResponse)
async def get_contract_metadata(contract_id: str, agent=Depends(get_agent)):
    """
    Returns the full metadata for a contract ID cited in the agent's XAI justification.
    - Path parameter: contract_id (string)
    - Response body: ContractMetadataResponse
    Returns 404 if contract not found.
    """
    try:
        metadata = agent.get_contract_metadata(contract_id)
        if metadata is None:
            logger.error(f"Contract {contract_id} not found in metadata folders")
            raise HTTPException(
                status_code=404,
                detail=f"Contract {contract_id} not found in metadata folders"
            )
        # Determine found_in
        found_in = metadata.get("found_in", "train" if "train" in metadata.get("source", "") else "test")
        # Extract additional_parties
        basic_info = metadata.get("basic_info", {})
        business_context = metadata.get("synthetic_business_context", {})
        additional_parties = basic_info.get("additional_parties", [])
        if additional_parties is None:
            additional_parties = []
        response = ContractMetadataResponse(
            contract_id=metadata.get("contract_id", contract_id),
            party_a=basic_info.get("party_a", ""),
            party_b=basic_info.get("party_b", ""),
            additional_parties=additional_parties,
            effective_date=basic_info.get("effective_date", ""),
            jurisdiction=basic_info.get("jurisdiction", ""),
            deal_value_usd=business_context.get("deal_value_usd", 0.0),
            outcome_summary=business_context.get("outcome_summary", ""),
            clause_mapping=metadata.get("clause_mapping", []),
            found_in=found_in
        )
        logger.info(f"/api/contract/{contract_id} success")
        return response
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Internal error in /api/contract/{contract_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e) or "Internal server error.")
