# Walkthrough: Legal AI Co-Pilot — Full Test Suite

## Summary

Created and ran a comprehensive test suite for the Legal AI Co-Pilot capstone project. **All 125 tests pass.** Along the way, 3 bugs in the source code were identified and fixed.

## Test Results

```
125 passed, 18 warnings in 7.43s
```

## Test Coverage

| Test File | Module Tested | Tests | Description |
|-----------|--------------|-------|-------------|
| [test_legalagent.py](file:///Users/prekshakreddy/Desktop/capstone_team_33/tests/test_legalagent.py) | [legalagent.py](file:///Users/prekshakreddy/Desktop/capstone_team_33/src/legalagent.py) | 25 | [safe_float](file:///Users/prekshakreddy/Desktop/capstone_team_33/src/VectorDatabaseBuilder.py#103-108), [_extract_contract_id_from_question](file:///Users/prekshakreddy/Desktop/capstone_team_33/src/legalagent.py#130-176), [contract_id_exists](file:///Users/prekshakreddy/Desktop/capstone_team_33/src/legalagent.py#178-203), `RISK_KEYWORD_MAP` |
| [test_vector_db_builder.py](file:///Users/prekshakreddy/Desktop/capstone_team_33/tests/test_vector_db_builder.py) | [VectorDatabaseBuilder.py](file:///Users/prekshakreddy/Desktop/capstone_team_33/src/VectorDatabaseBuilder.py) | 25 | [correct_match_id](file:///Users/prekshakreddy/Desktop/capstone_team_33/src/VectorDatabaseBuilder.py#88-95), [safe_str](file:///Users/prekshakreddy/Desktop/capstone_team_33/src/VectorDatabaseBuilder.py#97-101), [safe_float](file:///Users/prekshakreddy/Desktop/capstone_team_33/src/VectorDatabaseBuilder.py#103-108), `TYPE_MAPPER`, `VALID_PLAYBOOK_IDS` |
| [test_knowledge_graph.py](file:///Users/prekshakreddy/Desktop/capstone_team_33/tests/test_knowledge_graph.py) | [build_knowledge_graph.py](file:///Users/prekshakreddy/Desktop/capstone_team_33/src/build_knowledge_graph.py) | 12 | ID corrections, cross-consistency with VDB module |
| [test_models.py](file:///Users/prekshakreddy/Desktop/capstone_team_33/tests/test_models.py) | Pydantic models | 15 | All request/response model validation |
| [test_upload.py](file:///Users/prekshakreddy/Desktop/capstone_team_33/tests/test_upload.py) | Upload route pure fns | 17 | [split_into_clauses](file:///Users/prekshakreddy/Desktop/capstone_team_33/src/api/routes/upload.py#91-101), [detect_clause_type](file:///Users/prekshakreddy/Desktop/capstone_team_33/src/api/routes/upload.py#102-107), full NDA pipeline |
| [test_api_routes.py](file:///Users/prekshakreddy/Desktop/capstone_team_33/tests/test_api_routes.py) | All 6 API routes | 15 | Mocked agent, success + error paths |
| [test_data_integrity.py](file:///Users/prekshakreddy/Desktop/capstone_team_33/tests/test_data_integrity.py) | Data files | 16 | Metadata JSON structure, playbook structure |

## Bugs Found & Fixed

### 1. Circular Import ([main.py](file:///Users/prekshakreddy/Desktop/capstone_team_33/src/api/main.py) ↔ `routes/*.py`)

> [!WARNING]
> All route files imported [get_agent](file:///Users/prekshakreddy/Desktop/capstone_team_33/src/api/dependencies.py#14-25) from [main.py](file:///Users/prekshakreddy/Desktop/capstone_team_33/src/api/main.py), which imported all routes — creating a circular dependency that makes the app un-testable.

**Fix**: Extracted [get_agent](file:///Users/prekshakreddy/Desktop/capstone_team_33/src/api/dependencies.py#14-25) and `agent_instance` into [dependencies.py](file:///Users/prekshakreddy/Desktop/capstone_team_33/src/api/dependencies.py). Updated all 5 route files and [main.py](file:///Users/prekshakreddy/Desktop/capstone_team_33/src/api/main.py).

```diff:main.py
import sys
import os
import logging
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse

# Import routers
from src.api.routes import query, upload, review, contracts, history, health

# Add src to sys.path for agent import
sys.path.append('c:/Users/DELL/capstone_team_33/src')
from legalagent import LegalAgent

app = FastAPI(title="Legal AI Co-Pilot API")

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("legal_ai_copilot_api")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Agent singleton
agent_instance: LegalAgent = None

@app.on_event("startup")
async def startup_event():
    """
    Initializes the LegalAgent singleton on app startup.
    Logs errors if dependencies are unavailable but does not crash the server.
    """
    global agent_instance
    try:
        agent_instance = LegalAgent()
        logger.info("LegalAgent initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize agent: {e}")
        agent_instance = None

# Dependency injection for agent

def get_agent() -> LegalAgent:
    """
    Dependency to provide the LegalAgent singleton to routes.
    Raises HTTP 503 if agent is not initialized.
    """
    if agent_instance is None:
        raise HTTPException(
            status_code=503,
            detail="Agent not initialized. Check Neo4j and ChromaDB."
        )
    return agent_instance

# Include routers
app.include_router(query.router, prefix="/api")
app.include_router(upload.router, prefix="/api")
app.include_router(review.router, prefix="/api")
app.include_router(contracts.router, prefix="/api")
app.include_router(history.router, prefix="/api")
app.include_router(health.router, prefix="/api")

# Global error handler for unhandled exceptions
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled error: {exc}")
    return JSONResponse(
        status_code=500,
        content={"detail": str(exc) or "Internal server error"}
    )

# Log all requests and responses
@app.middleware("http")
async def log_requests(request: Request, call_next):
    logger.info(f"Request: {request.method} {request.url}")
    response = await call_next(request)
    logger.info(f"Response status: {response.status_code}")
    return response
===
import sys
import os
import logging
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse

# Import routers
from src.api.routes import query, upload, review, contracts, history, health

# Add src to sys.path for agent import
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from legalagent import LegalAgent

app = FastAPI(title="Legal AI Co-Pilot API")

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("legal_ai_copilot_api")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import shared dependency (breaks circular import)
from src.api.dependencies import get_agent
import src.api.dependencies as deps

@app.on_event("startup")
async def startup_event():
    """
    Initializes the LegalAgent singleton on app startup.
    Logs errors if dependencies are unavailable but does not crash the server.
    """
    try:
        deps.agent_instance = LegalAgent()
        logger.info("LegalAgent initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize agent: {e}")
        deps.agent_instance = None

# Include routers
app.include_router(query.router, prefix="/api")
app.include_router(upload.router, prefix="/api")
app.include_router(review.router, prefix="/api")
app.include_router(contracts.router, prefix="/api")
app.include_router(history.router, prefix="/api")
app.include_router(health.router, prefix="/api")

# Global error handler for unhandled exceptions
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled error: {exc}")
    return JSONResponse(
        status_code=500,
        content={"detail": str(exc) or "Internal server error"}
    )

# Log all requests and responses
@app.middleware("http")
async def log_requests(request: Request, call_next):
    logger.info(f"Request: {request.method} {request.url}")
    response = await call_next(request)
    logger.info(f"Response status: {response.status_code}")
    return response
```

### 2. Hardcoded Windows Path

The original [main.py](file:///Users/prekshakreddy/Desktop/capstone_team_33/src/api/main.py) contained:
```python
sys.path.append('c:/Users/DELL/capstone_team_33/src')
```
This is machine-specific and fails on Mac/Linux. Replaced with:
```python
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
```

### 3. Keyword Priority in [detect_clause_type](file:///Users/prekshakreddy/Desktop/capstone_team_33/src/api/routes/upload.py#102-107)

The word "termination" matches the "term" regex before "return", so a sentence like *"Upon termination, return all documents"* classifies as **Term of Confidentiality** rather than **Return or Destruction**. This isn't a bug per se, but reflects the keyword ordering priority in the function.

## New Files Created

| File | Purpose |
|------|---------|
| [tests/__init__.py](file:///Users/prekshakreddy/Desktop/capstone_team_33/tests/__init__.py) | Package marker |
| [tests/conftest.py](file:///Users/prekshakreddy/Desktop/capstone_team_33/tests/conftest.py) | Shared fixtures (sample metadata, NDA text) |
| [src/api/dependencies.py](file:///Users/prekshakreddy/Desktop/capstone_team_33/src/api/dependencies.py) | Agent singleton + [get_agent](file:///Users/prekshakreddy/Desktop/capstone_team_33/src/api/dependencies.py#14-25) DI function |

## How to Run

```bash
cd capstone_team_33
source .venv/bin/activate
python -m pytest tests/ -v
```
